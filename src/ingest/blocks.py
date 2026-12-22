"""Đọc docx / md / pdf thành danh sách khối thống nhất: (kind, level, text|rows)."""

from __future__ import annotations

import re
from pathlib import Path

from src.common.text_norm import clean


def _docx(path: Path) -> list[tuple]:
    import docx
    from docx.text.paragraph import Paragraph

    d = docx.Document(str(path))
    out: list[tuple] = []
    for el in d.element.body.iterchildren():
        tag = el.tag.rsplit("}", 1)[-1]
        if tag == "p":
            p = Paragraph(el, d)
            t = clean(p.text)
            if not t:
                continue
            style = (p.style.name if p.style is not None else "") or ""
            m = re.match(r"(?:Heading|heading|Tiêu đề) (\d)", style)
            num = el.find(".//{*}numPr") is not None or style.startswith("List")
            out.append(("h", int(m[1]), t) if m else ("li" if num else "p", 0, t))
        elif tag == "tbl":
            rows = []
            # đọc thẳng XML: python-docx báo lỗi với bảng gộp ô không đều (hay gặp ở file chuyển từ .doc)
            for tr in el.iterchildren("{*}tr"):
                rows.append(
                    [
                        clean("\n".join(Paragraph(p, d).text for p in tc.iter("{*}p")))
                        for tc in tr.iterchildren("{*}tc")
                    ]
                )
            out.append(("table", 0, rows))
    return out


def _md(path: Path) -> list[tuple]:
    out: list[tuple] = []
    rows: list[list[str]] = []
    strip = lambda s: clean(re.sub(r"\*\*|__|`", "", s).replace("\\", ""))  # noqa: E731

    def flush() -> None:
        nonlocal rows
        if rows:
            out.append(("table", 0, rows))
            rows = []

    for ln in path.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = [strip(c) for c in s.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
                rows.append(cells)
            continue
        flush()
        if not s:
            continue
        if m := re.match(r"(#{1,6})\s+(.*)", s):
            out.append(("h", len(m[1]), strip(m[2])))
        elif m := re.match(r"(?:\d+[.)]|[-*])\s+(.*)", s):
            out.append(("li", 0, strip(m[1])))
        else:
            out.append(("p", 0, strip(s)))
    flush()
    return out


def _pdf(path: Path) -> list[tuple]:
    import pdfplumber

    out: list[tuple] = []
    with pdfplumber.open(str(path)) as pdf:
        for pg in pdf.pages:
            pg = pg.filter(lambda o: o.get("upright", True))  # bỏ chữ chìm xoay nghiêng
            for ln in (pg.extract_text() or "").splitlines():
                if t := clean(ln):
                    out.append(("p", 0, t))
    return out


def read_blocks(path: Path) -> list[tuple]:
    ext = path.suffix.lower()
    if ext == ".docx":
        return _docx(path)
    if ext == ".md":
        return _md(path)
    if ext == ".pdf":
        return _pdf(path)
    raise ValueError(f"Chưa hỗ trợ định dạng {ext}: {path.name} (hãy lưu lại thành .docx)")
