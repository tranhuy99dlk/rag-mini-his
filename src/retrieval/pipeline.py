"""Truy xuất lai: định tuyến → BM25 + dense → RRF → (lọc hiệu lực TRƯỚC) rerank → ngưỡng tin cậy."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

import numpy as np

from src.common.text_norm import best_section, doc_refs, has_accents, tokenize

from .dap_an import ca_nhan, loai_can
from .index import Index
from .rerank import LexicalReranker, make_reranker
from .router import clinical, route
from .temporal import Registry, in_force


@dataclass
class Hit:
    row: int
    chunk: dict
    score: float
    rrf: float
    rank_bm25: int | None = None
    rank_dense: int | None = None


@dataclass
class Retrieval:
    route: str
    signals: dict
    hits: dict[str, list[Hit]] = field(default_factory=dict)  # theo kho, đã qua ngưỡng
    below: dict[str, float] = field(default_factory=dict)  # kho bị loại vì dưới ngưỡng → điểm cao nhất
    ranked: dict[str, list[Hit]] = field(default_factory=dict)  # trước ngưỡng, để tính chỉ số truy xuất
    linked: list[str] = field(default_factory=list)  # chunk Kho B tìm được qua dẫn chiếu trong Kho A
    gap: str = ""  # văn bản cũ khớp nhất nhưng bản thay thế chưa có trong kho
    missing: list[str] = field(
        default_factory=list
    )  # văn bản còn hiệu lực được gọi tên nhưng chưa có bản gốc trong kho
    thieu: str = ""  # có đoạn đúng chủ đề nhưng không chứa loại thông tin được hỏi
    clinical: bool = False  # câu hỏi chuyên môn lâm sàng, không truy xuất
    expired: list[dict] = field(default_factory=list)  # văn bản hết hiệu lực liên quan (để thông báo)

    @property
    def top(self) -> list[Hit]:
        return [h for k in ("A", "B") for h in self.hits.get(k, [])]


class Retriever:
    def __init__(self, cfg: dict, index: Index, registry: Registry):
        self.cfg, self.ix, self.reg = cfg, index, registry
        self.rr = make_reranker(cfg, index)
        self.co_don_vi = any(
            c["meta"].get("don_vi") and c["kho"] == "A" for c in index.chunks
        )  # có quy trình riêng của đơn vị
        self.lex = self.rr if isinstance(self.rr, LexicalReranker) else LexicalReranker(index)

    # ---- mặt nạ hiệu lực
    def _force_mask(self, as_of: date) -> np.ndarray:
        only_checked = self.cfg["guardrails"]["require_verified_registry"]
        return np.array(
            [
                in_force(c["meta"], as_of)
                and (c["kho"] == "A" or c["meta"]["da_kiem_tra"] or not only_checked)
                for c in self.ix.chunks
            ]
        )

    def _named_docs(self, q: str) -> list[dict]:
        """Văn bản được gọi đích danh trong câu hỏi, khớp với sổ đăng ký."""
        out = []
        for kind, no, year in doc_refs(q):
            for r in self.reg.rows:
                p = r["key"].split("/")
                k = p[-1].split("-")[0].lower()
                if p[0] == no and k == kind and (year is None or year in p):
                    out.append(r)
        return out

    def _candidates(self, q: str, mask: np.ndarray, screen: dict | None) -> list[Hit]:
        r = self.cfg["retrieval"]
        ranks: dict[str, dict[int, int]] = {}
        accents = has_accents(q) or not any(ch.isalpha() for ch in q)
        if r["bm25"]["enabled"]:
            s = np.where(mask, self.ix.score_bm25(tokenize(q, self.ix.segmenter, accents), accents), 0)
            order = [int(i) for i in np.argsort(-s, kind="stable")[: r["bm25"]["top_k"]] if s[i] > 0]
            ranks["bm25"] = {i: n for n, i in enumerate(order, 1)}
        if r["dense"]["enabled"]:
            s = np.where(mask, self.ix.score_dense(q), -9)
            order = [int(i) for i in np.argsort(-s, kind="stable")[: r["dense"]["top_k"]] if s[i] > 0]
            ranks["dense"] = {i: n for n, i in enumerate(order, 1)}
        f = r["fusion"]
        rrf: dict[int, float] = {}
        for name, d in ranks.items():
            for i, n in d.items():
                rrf[i] = rrf.get(i, 0) + f[f"weight_{name}"] / (f["k"] + n)
        if screen:
            for i in rrf:
                if screen["menu_path"] and screen["menu_path"] in self.ix.chunks[i]["meta"].get(
                    "menu_path", ""
                ):
                    rrf[i] *= self.cfg["context_boost"]["factor"]
        order = sorted(rrf, key=lambda i: (-rrf[i], i))
        return [
            Hit(
                i, self.ix.chunks[i], 0.0, rrf[i], ranks.get("bm25", {}).get(i), ranks.get("dense", {}).get(i)
            )
            for i in order
        ]

    def _confidence(self, q: str, hits: list[Hit]) -> None:
        rows = [h.row for h in hits]
        on = self.cfg["retrieval"]["rerank"]["enabled"]
        if not has_accents(q) and any(c.isalpha() for c in q) and isinstance(self.rr, LexicalReranker):
            s = self.lex.score_plain(q, rows)
        else:
            s = (self.rr if on else self.lex).score(q, rows)
        for h, v in zip(hits, s, strict=True):
            h.score = float(v)

    def search(
        self,
        question: str,
        as_of: date | None = None,
        screen: dict | None = None,
        force_route: str | None = None,
    ) -> Retrieval:
        as_of = as_of or date.today()
        r = self.cfg["retrieval"]
        rt, sig = route(question)
        rt = force_route or rt
        if (
            rt == "B" and self.co_don_vi
        ):  # "quy định" có thể là quy định của đơn vị: tìm cả hai kho, giữ kho khớp hơn
            rt = "auto"
        res = Retrieval(rt, sig)
        if ca_nhan(question):
            res.thieu = "thông tin cá nhân"
            return res
        if clinical(question, rt):
            res.clinical = True
            return res
        kq = r["rerank"]["top_k"]
        fmask = (
            self._force_mask(as_of) if r["temporal_filter"]["enabled"] else np.ones(len(self.ix.chunks), bool)
        )
        named = self._named_docs(question)
        if named and r["temporal_filter"]["enabled"]:
            live = [d for d in named if in_force(d, as_of)]
            if live and not any(
                d.get("file") for d in live
            ):  # hỏi đúng văn bản mới mà kho chưa có: chỉ dùng tài liệu tổng hợp (kho A)
                res.missing = [d["so_van_ban"] for d in live]
                res.gap = live[0]["so_van_ban"]
                rt = res.route = force_route or "AB"
        for kho in ("A", "B") if rt in ("AB", "auto") else (rt,):
            mask = fmask & (self.ix.kho == kho)
            if (
                kho == "B" and named
            ):  # hỏi đích danh văn bản còn hiệu lực có trong kho → chỉ tìm trong văn bản đó
                keys = {d["key"] for d in named}
                if r["temporal_filter"]["enabled"] and not any(
                    in_force(d, as_of) for d in named
                ):  # chỉ gọi tên văn bản cũ → chuyển sang bản thay thế
                    succ = [(d, self.reg.successor(d["so_van_ban"], as_of)) for d in named]
                    keys = {s["key"] for _, s in succ if s and s.get("file")}
                    if (
                        not keys
                    ):  # bản thay thế chưa có trong kho → thiếu căn cứ, không trả lời bằng văn bản khác
                        res.gap = named[0]["so_van_ban"]
                sub = mask & np.array(
                    [
                        c["kho"] == "B" and self.reg.get(c["meta"]["so_van_ban"])["key"] in keys
                        for c in self.ix.chunks
                    ]
                )
                mask = sub if sub.any() else mask
            cands = self._candidates(
                question, mask, screen if kho == "A" and self.cfg["context_boost"]["enabled"] else None
            )
            cands = cands[: r["rerank"]["candidates"]]
            self._confidence(question, cands)
            if kho == "B" and rt == "AB" and r["linked_hop"]["enabled"] and res.hits.get("A"):
                self._linked(question, res, cands, mask)
            if r["rerank"]["enabled"]:
                cands.sort(key=lambda h: (-h.score, -h.rrf, h.row))
            res.ranked[kho] = cands
            thr = r["threshold"][kho] or 0.0
            best = max((h.score for h in cands[:kq]), default=0.0)
            gap = ""
            if r["temporal_filter"]["enabled"] and not named and not (kho == "B" and res.linked):
                gap = self._successor_gap(question, as_of, fmask, best, kho)
                res.gap = res.gap or gap
            if gap or (kho == "B" and res.gap):
                best = 0.0
            if cands and best > 0 and best >= thr:
                k = r["quota_ab"] if rt == "AB" else kq
                res.hits[kho] = [h for h in cands[:k] if h.score >= 0.6 * best]
            else:
                res.below[kho] = round(best, 3)
        if rt == "auto" and len(res.hits) == 2:  # không rõ ý định: giữ kho trội hơn
            a, b = res.hits["A"][0].score, res.hits["B"][0].score
            if abs(a - b) > 0.1:
                res.below["B" if a > b else "A"] = min(a, b)
                res.hits.pop("B" if a > b else "A")
        self._dung_loai(question, res)
        if r["temporal_filter"]["enabled"] and ("B" in res.ranked or res.gap or not res.hits):
            res.expired = self._expired(
                question, as_of, fmask, named, bool(res.hits) if rt == "auto" else "B" in res.hits, res.gap
            )
        return res

    def _dung_loai(self, q: str, res: Retrieval) -> None:
        """Đưa đoạn có đúng loại thông tin lên trước; không đoạn nào có thì bỏ kho đó."""
        can = loai_can(q)
        if not can:
            return
        for kho in list(res.hits):
            co = [
                h
                for h in res.hits[kho]
                if any(p >= 0.3 and can[0].search(x) for p, x in self.lex.dong(q, h.chunk["content"]))
            ]
            if co:
                res.hits[kho] = co + [h for h in res.hits[kho] if h not in co]
            else:
                res.below[kho] = round(res.hits.pop(kho)[0].score, 3)
                res.thieu = can[1]
        if res.hits:
            res.thieu = ""

    def _linked(self, q: str, res: Retrieval, cands: list[Hit], mask: np.ndarray) -> None:
        """Bước nhảy theo dẫn chiếu: quy trình ở Kho A ghi "Căn cứ: <số văn bản> – <vị trí>" → lấy đúng đoạn đó ở Kho B.
        Vẫn qua mặt nạ hiệu lực, nên căn cứ đã hết hiệu lực không được dùng."""
        top = res.hits["A"][0]
        m = re.search(r"Căn cứ: (.+)", best_section(q, top.chunk["content"]))
        if not m:
            return
        docs = {d["key"] for d in self._named_docs(m[1])}
        fields = set(re.findall(r"\b[A-Z]{2,}(?:_[A-Z0-9]+)+\b", m[1]))
        dieu, khoan = re.search(r"Điều (\w+)", m[1]), re.search(r"Khoản (\d+)", m[1])
        bang, pl = re.search(r"Bảng \d+", m[1]), re.search(r"Phụ lục [IVXLC]+(?:, Mẫu số \d+)?", m[1])
        for i in np.flatnonzero(mask):
            c = self.ix.chunks[i]
            t = c["meta"]
            if self.reg.get(t["so_van_ban"])["key"] not in docs:
                continue
            ok = (
                (fields and bang and t["phu_luc"] == bang[0] and fields & set(t.get("chi_tieu", [])))
                or (dieu and t["dieu"] == dieu[1] and (not khoan or not t["khoan"] or khoan[1] in t["khoan"]))
                or (pl and t["phu_luc"] == pl[0] and "tối đa không quá 30 ngày" in c["content"])
            )
            if ok:
                old = next((h for h in cands if h.row == i), None)
                if old:
                    old.score = max(old.score, top.score)
                else:
                    cands.append(Hit(int(i), c, top.score, 0.0))
                res.linked.append(c["chunk_id"])

    def _successor_gap(self, q: str, as_of: date, fmask: np.ndarray, best: float, kho: str = "B") -> str:
        """Văn bản CŨ khớp câu hỏi hơn hẳn mọi văn bản còn hiệu lực, mà bản thay thế chưa có trong kho
        → chủ đề này đang thiếu căn cứ, từ chối thay vì trả lời bằng văn bản lạc đề."""
        if not (mask := ~fmask & (self.ix.kho == kho)).any():
            return ""
        c = self._candidates(q, mask, None)[: self.cfg["retrieval"]["rerank"]["candidates"]]
        self._confidence(q, c)
        for h in sorted(c, key=lambda h: -h.score)[:1]:
            so = h.chunk["meta"]["so_van_ban"]
            s = self.reg.successor(so, as_of)
            if h.score >= best + self.cfg["retrieval"]["gap_margin"] and not (s and s.get("file")):
                return so
        return ""

    def _expired(
        self, q: str, as_of: date, fmask: np.ndarray, named: list[dict], has_b: bool, res_gap: str = ""
    ) -> list[dict]:
        rows = {
            d["key"]: d
            for d in named
            if d.get("ngay_het_hieu_luc") and d["ngay_het_hieu_luc"] <= as_of.isoformat()
        }
        if res_gap and self.reg.get(res_gap).get("ngay_het_hieu_luc"):
            rows.setdefault(self.reg.get(res_gap)["key"], self.reg.get(res_gap))
        elif not has_b:  # không có căn cứ còn hiệu lực: xem có văn bản cũ nào nói về việc này
            c = self._candidates(q, ~fmask, None)[:5]
            for h, s in zip(c, self.lex.score(q, [h.row for h in c]), strict=True):
                d = self.reg.get(h.chunk["meta"]["so_van_ban"])
                if s >= 0.55 and d.get("ngay_het_hieu_luc"):
                    rows.setdefault(d["key"], d)
        out = []
        for d in list(rows.values())[:3]:
            s = self.reg.successor(d["so_van_ban"], as_of)
            out.append(
                {
                    "so_van_ban": d["so_van_ban"],
                    "het_tu": d["ngay_het_hieu_luc"],
                    "thay_boi": s["so_van_ban"] if s else d.get("bi_thay_the_boi", ""),
                    "co_trong_kho": bool(s and s.get("file")),
                }
            )
        return out
