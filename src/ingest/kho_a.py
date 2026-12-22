"""Nạp Kho A: tài liệu HDSD theo khuôn QT-x.y (dùng chung cho HDSD Mini-HIS và HDSD HIS-AIO-CLOUD)."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from src.common.text_norm import clean, n_words, strip_accents

from .blocks import read_blocks

QT = re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+)?(QT-(?:[A-Z]+-)?\d+(?:\.\d+)*)[.:]?\s*(.*)$")
ROLES = {
    "bac_si": "bác sĩ|bác sỹ",
    "dieu_duong": "điều dưỡng",
    "duoc": "dược",
    "tiep_don": "tiếp đón|tiếp nhận",
    "thu_ngan": "thu ngân|kế toán|viện phí",
    "ktv_cls": "kỹ thuật viên|ktv|xét nghiệm",
    "quan_tri": "quản trị",
    "it": r"\bit\b|cntt",
}
LABELS = ("mục đích", "vai trò", "menu", "điều kiện trước", "tiền điều kiện")


def _roles(s: str) -> list[str]:
    return [k for k, rx in ROLES.items() if re.search(rx, s, re.I)] or ["khac"]


def _sha(s: str, n: int = 16) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:n]


def _split(lines: list[str], head: str, max_words: int) -> list[str]:
    """Cắt ở ranh giới giữa hai bước, lặp lại phần đầu ở mỗi mảnh."""
    parts, cur = [], []
    budget = max(80, max_words - n_words(head))
    for ln in lines:
        if cur and n_words(" ".join(cur)) + n_words(ln) > budget:
            parts.append(cur)
            cur = []
        cur.append(ln)
    parts.append(cur)
    return [head + "\n" + "\n".join(p) for p in parts]


def parse_hdsd(
    path: Path, ten: str, phien_ban: str, max_words: int, pages: dict[str, int] | None
) -> list[dict]:
    blocks = read_blocks(path)
    phan = ""
    qts: list[dict] = []
    cur: dict | None = None
    step = 0
    for kind, level, val in blocks:
        if kind == "h":
            m = QT.match(val)
            if m:
                cur = {"code": m[1], "title": m[2], "phan": phan, "info": {}, "lines": [], "steps": 0}
                qts.append(cur)
                step = 0
                continue
            low = val.lower()
            if cur is not None and (level > 2 or "bước thực hiện" in low):
                cur["lines"].append(val + ":")
                step = 0
                continue
            phan, cur = val, None
            continue
        if cur is None:
            continue
        if kind == "table":
            is_info = val and val[0] and val[0][0].lower().strip(": ") in LABELS
            for r in val:
                if is_info and len(r) >= 2:
                    cur["info"][r[0].lower().strip(": ")] = " ".join(x for x in r[1:] if x)
                else:
                    cur["lines"].append(" | ".join(x for x in r if x))
        elif kind == "li":
            step += 1
            cur["steps"] += 1
            cur["lines"].append(f"{step}. {val}")
        else:
            if re.match(r"các bước", val, re.I):
                step = 0
            elif re.match(r"(kết quả|lưu ý|cách xử lý|nguyên nhân)", val, re.I):
                step = 0
            cur["lines"].append(val)

    out = []
    for q in qts:
        info = q["info"]
        head = [f"{q['code']}. {q['title']}"]
        if q["phan"]:
            head.append(f"Phần: {q['phan']}")
        for k in LABELS:
            if info.get(k):
                head.append(f"{k.capitalize()}: {info[k]}")
        body = q["lines"]
        text = "\n".join(head + body)
        parts = [text] if n_words(text) <= max_words else _split(body, "\n".join(head), max_words)
        page = (pages or {}).get(q["code"])
        for i, p in enumerate(parts):
            label = f"[HDSD {ten} – Mục {q['code']}" + (f", tr. {page}]" if page else "]")
            out.append(
                {
                    "chunk_id": "A:" + _sha(f"{ten}|{phien_ban}|{q['code']}|{i}"),
                    "kho": "A",
                    "title": f"{q['code']}. {q['title']}",
                    "content": clean(p),
                    "citation_label": label,
                    "meta": {
                        "ten_tai_lieu": ten,
                        "phan_he": q["phan"],
                        "phien_ban_tai_lieu": phien_ban,
                        "muc": q["code"],
                        "qt_codes": [q["code"]],
                        "menu_path": info.get("menu", ""),
                        "trang": page,
                        "part": i,
                        "vai_tro_nguoi_dung": _roles(info.get("vai trò", "")),
                        "can_xac_nhan": "cần xác nhận" in p.lower(),
                    },
                }
            )
    return out


def merge_small(chunks: list[dict], min_words: int, max_words: int) -> list[dict]:
    """Gộp quy trình ngắn liền kề trong cùng phần cho đủ min_words (NGUYEN_TAC 3.1: 300–500 từ)."""
    out: list[dict] = []
    for c in chunks:
        p = out[-1] if out else None
        if (
            p
            and p["meta"]["phan_he"] == c["meta"]["phan_he"]
            and p["meta"]["ten_tai_lieu"] == c["meta"]["ten_tai_lieu"]
            and n_words(p["content"]) < min_words
            and n_words(p["content"]) + n_words(c["content"]) <= max_words
        ):
            m, cm = p["meta"], c["meta"]
            p["content"] += "\n\n" + c["content"]
            p["title"] += " / " + c["title"]
            m["qt_codes"] = m["qt_codes"] + [x for x in cm["qt_codes"] if x not in m["qt_codes"]]
            m["menu_path"] = "; ".join(dict.fromkeys(filter(None, [m["menu_path"], cm["menu_path"]])))
            m["vai_tro_nguoi_dung"] = sorted(set(m["vai_tro_nguoi_dung"] + cm["vai_tro_nguoi_dung"]))
            m["can_xac_nhan"] = m["can_xac_nhan"] or cm["can_xac_nhan"]
            m["trang_cuoi"] = cm["trang"] or m.get("trang_cuoi")
            t0, t1 = m["trang"], m.get("trang_cuoi")
            tr = f", tr. {t0}" + (f"–{t1}" if t1 and t1 != t0 else "") if t0 else ""
            p["citation_label"] = f"[HDSD {m['ten_tai_lieu']} – Mục {', '.join(m['qt_codes'])}{tr}]"
            p["chunk_id"] = "A:" + _sha(m["ten_tai_lieu"] + m["phien_ban_tai_lieu"] + "|".join(m["qt_codes"]))
        else:
            out.append(json.loads(json.dumps(c)))
    return out


def page_map(pdf: Path) -> dict[str, int]:
    """Tìm trang chứa tiêu đề từng QT trong bản PDF (bỏ qua mục lục: lấy lần xuất hiện cuối ở đầu dòng)."""
    import pdfplumber

    pages: dict[str, int] = {}
    with pdfplumber.open(str(pdf)) as doc:
        for i, pg in enumerate(doc.pages, 1):
            for ln in (pg.extract_text() or "").splitlines():
                m = QT.match(clean(ln))
                if (
                    m
                    and not re.search(r"\.{4,}|\s\d+$", ln)
                    and not re.match(r"[,;)]", clean(ln)[len(m[1]) :])
                ):  # bỏ dòng chỉ nhắc tới mã
                    pages.setdefault(m[1], i)
    return pages


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", strip_accents(s).lower()).strip("-")
