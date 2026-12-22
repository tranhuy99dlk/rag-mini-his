"""Luồng xử lý trọn vẹn một câu hỏi (SPEC mục 8.4)."""

from __future__ import annotations

import re
import time
from datetime import date

from src.common.pii import scrub
from src.common.text_norm import clean
from src.ingest.don_vi import CHUA_CHOT
from src.ingest.nguon import doc_so
from src.retrieval.index import Index
from src.retrieval.pipeline import Retriever
from src.retrieval.temporal import Registry

from . import guardrails, texts
from .llm import make_llm


def vn(iso: str) -> str:
    return "/".join(reversed(iso.split("-")))


class Assistant:
    def __init__(self, cfg: dict, index: Index | None = None, registry: Registry | None = None, llm=None):
        if None in cfg["retrieval"]["threshold"].values():  # P4: chưa có ngưỡng thì trợ lý không biết từ chối
            raise SystemExit(
                "Chưa hiệu chỉnh ngưỡng từ chối. Chạy: make calibrate MODE=real, rồi điền threshold trong config.yaml."
            )
        self.cfg = cfg
        self.index = index or Index.load(cfg)
        self.registry = registry or Registry(doc_so())
        self.retriever = Retriever(cfg, self.index, self.registry)
        self.llm = llm or make_llm(cfg)

    def ask(self, question: str, as_of: date | None = None, screen: dict | None = None) -> dict:
        t0 = time.perf_counter()
        as_of = as_of or date.today()
        q, pii = scrub(clean(question)[:1000])
        res = self.retriever.search(re.sub(r"\[[a-z_]+\]", " ", q).strip(), as_of, screen)
        out = {
            "question": q,
            "pii": pii,
            "route": res.route,
            "as_of_date": as_of.isoformat(),
            "refused": False,
            "refuse_reason": "",
            "answer": "",
            "citations": [],
            "disclaimer": "",
            "warnings": [],
            "attempts": 0,
            "linked": res.linked,
            "retrieved": [
                {
                    "chunk_id": h.chunk["chunk_id"],
                    "label": h.chunk["citation_label"],
                    "score": round(h.score, 3),
                    "bm25": h.rank_bm25,
                    "dense": h.rank_dense,
                }
                for h in res.top
            ],
        }
        w = out["warnings"]
        if pii:
            w.append("Đã che thông tin cá nhân trong câu hỏi trước khi xử lý. " + texts.PII_HINT)

        draft, why, ids = "", "", guardrails.source_ids(res.top)
        if ids and (
            cc := self._chua_chot(q, res)
        ):  # tài liệu có nhắc tới nhưng để trống: trả lời không biết, không để LLM đoán
            ids, chua = {}, cc
        else:
            chua = ""
        if not ids:
            why = (
                chua or f"tài liệu không nêu {res.thieu}"
                if chua or res.thieu
                else "câu hỏi chuyên môn lâm sàng, ngoài phạm vi"
                if res.clinical
                else f"{res.gap} đã hết hiệu lực chưa có bản thay thế, hoặc chưa có bản gốc trong kho"
                if res.gap
                else "điểm truy xuất dưới ngưỡng tin cậy"
            )
        else:
            for _ in range(1 + self.cfg["generation"]["citation_retry"]):
                out["attempts"] += 1
                draft = self.llm(q, ids, why)
                if "<REFUSE>" in draft or not draft:
                    why, draft = "mô hình báo ngữ cảnh không đủ", ""
                    break
                ok, why = guardrails.check(draft, ids, q, self.cfg)
                if ok:
                    break
                draft = ""
        if draft:
            out["answer"], out["citations"] = guardrails.render(draft, ids)
            self._notes(out, res, as_of)
        else:
            out.update(refused=True, refuse_reason=why, answer=texts.REFUSAL)
        if chua:
            w.append(chua)
        elif res.thieu:
            w.append(
                "Trợ lý không cung cấp thông tin cá nhân."
                if res.thieu == "thông tin cá nhân"
                else f"Tài liệu hiện có không nêu {res.thieu} cho việc này."
            )
        for e in res.expired:
            w.append(self._expired_msg(e, "Văn bản"))
        out["latency_ms"] = round((time.perf_counter() - t0) * 1000)
        return out

    def _chua_chot(self, q: str, res) -> str:
        """Câu hỏi về con số, thời hạn, người phụ trách mà đúng dòng trả lời đang ghi "(chưa chốt)"."""
        if not re.search(
            r"bao lâu|bao nhiêu|mấy |khi nào|thời hạn|thời gian|lúc nào|hạn |tỷ lệ|định kỳ|\bai\b", q, re.I
        ):
            return ""
        top = max(res.top, key=lambda h: h.score)
        muc, dong = max(self.retriever.lex.dong(q, top.chunk["content"]), default=(0.0, ""))
        return (
            f"{top.chunk['citation_label']} có nhắc tới việc này nhưng ghi là chưa chốt, nên tôi không trả lời thay tài liệu."
            if muc >= 0.4 and CHUA_CHOT in dong
            else ""
        )

    def _notes(self, out: dict, res, as_of: date) -> None:
        w, ix = out["warnings"], self.index
        if res.missing:
            w.append(
                f"Kho tri thức chưa có bản gốc {', '.join(res.missing)}; câu trả lời dựa trên tài liệu tổng hợp của dự án, cần đối chiếu bản gốc."
            )
        used = [ix.chunks[ix.pos[c["chunk_id"]]] for c in out["citations"]]
        if res.route == "AB":
            for k, name in (("A", "tài liệu HDSD"), ("B", "văn bản quy định còn hiệu lực")):
                if k in res.below:
                    w.append(f"Chưa tìm thấy căn cứ đủ tin cậy trong {name} cho phần còn lại của câu hỏi.")
        if any(c["kho"] == "B" for c in used) or res.route in ("B", "AB"):
            out["disclaimer"] = texts.DISCLAIMER_BHYT
        if CHUA_CHOT in out["answer"]:
            w.append("Chỗ ghi (chưa chốt) là nội dung tài liệu còn để trống; tôi không biết giá trị đúng.")
        if any(c["meta"].get("can_xac_nhan") for c in used):
            w.append("Bước này trong HDSD đang chờ xác nhận.")
        b = [c for c in used if c["kho"] == "B"]
        if un := sorted({c["meta"]["so_van_ban"] for c in b if not c["meta"]["da_kiem_tra"]}):
            w.append(f"Hiệu lực của {', '.join(un)} chưa được kiểm tra chéo trong sổ đăng ký.")
        for so, sua in sorted(
            {(c["meta"]["so_van_ban"], c["meta"]["sua_doi_boi"]) for c in b if c["meta"].get("sua_doi_boi")}
        ):
            miss = [
                x.strip() for x in sua.split(";") if (r := self.registry.get(x.strip())) and not r.get("file")
            ]
            if miss:
                w.append(
                    f"{so} đã được sửa đổi bởi {', '.join(miss)}; kho tri thức chưa có bản gốc các văn bản sửa đổi này."
                )
        for c in b:
            for f, d in c["meta"].get("da_doi", {}).items():
                w.append(
                    f"{c['meta']['phu_luc']}, trường {f} trong đoạn trích đã đổi theo QĐ 3556/QĐ-BYT và các bản sửa trước đó: {d}. Dùng giá trị mới."
                )
        own = {
            self.registry.get(c["meta"]["so_van_ban"])["key"]
            for c in b
            if self.registry.get(c["meta"]["so_van_ban"])
        }
        if any(c["meta"].get("can_doi_chieu") for c in b):
            w.append("Đoạn trích lấy từ trang PDF có chữ in đè lên nhau; đối chiếu bản gốc trước khi dùng.")
        for e in self.registry.stale_refs("\n".join(c["content"] for c in b), as_of, own):
            if (
                e["thay_boi"]
                and self.registry.get(e["thay_boi"])
                and self.registry.get(e["thay_boi"])["key"] in own
            ):
                continue  # điều khoản thi hành của chính văn bản thay thế, không phải dẫn chiếu lỗi thời
            w.append(self._expired_msg(e, "Đoạn trích có dẫn chiếu văn bản cũ:"))

    @staticmethod
    def _expired_msg(e: dict, lead: str) -> str:
        s = f"{lead} {e['so_van_ban']} đã hết hiệu lực từ {vn(e['het_tu'])}"
        if e["thay_boi"]:
            s += f", thay bằng {e['thay_boi']}" + (
                "" if e["co_trong_kho"] else " (chưa có trong kho tri thức)"
            )
        return s + "."
