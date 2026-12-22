"""Che thông tin cá nhân trong câu hỏi TRƯỚC khi xử lý và ghi log (P2, R5)."""

from __future__ import annotations

import re
import unicodedata

from .text_norm import nfc

_SURNAMES = "Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Đinh|Trương|Đoàn|Lâm|Mai|Trịnh|Đào|Cao|Tạ|Hà|Lương|Châu|Thái|Tô|Quách|Lưu|Chu"
# dải À-Ỹ trong Unicode xen cả chữ thường, nên phải liệt kê chữ hoa
_HOA = "A-ZĐ" + "".join(
    c
    for c in map(chr, range(0xC0, 0x1EF9))
    if c.isupper() and unicodedata.normalize("NFD", c)[0] in "AEIOUYaeiouy"
)
_CAP = rf"[{_HOA}][a-zà-ỹđ]+"
_CTX = (
    r"(?:bệnh nhân|người bệnh|bn|b/n|ông|bà|cháu|bé|chị|anh|cô|chú|bác sĩ|bs|bs\.|điều dưỡng|đd|họ tên|tên)"
)

RULES: list[tuple[str, re.Pattern]] = [
    ("the_bhyt", re.compile(r"\b[A-Z]{2}\s?\d(?:[\s.-]?\d){12}\b", re.I)),
    ("cccd", re.compile(r"(?<![\d/])\d{3}[\s.]?\d{3}[\s.]?\d{3}[\s.]?\d{3}(?![\d/])")),
    ("dien_thoai", re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){9}(?!\d)")),
    ("cmnd_ma", re.compile(r"(?<![\d/])\d{8,10}(?![\d/])")),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")),
    (
        "ma_bn",
        re.compile(
            r"\b(?:BN|MBN|HSBA|BA|MaBN|mã bn|mã bệnh nhân|mã hồ sơ|số hồ sơ)[\s:.#-]*(?!TEST)[A-Z]{0,3}\d{3,}\b",
            re.I,
        ),
    ),
    (
        "ngay_sinh",
        re.compile(
            r"(?:sinh(?:\s+(?:ngày|năm))?|ns|dob)\s*[:.]?\s*\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|(?:sinh năm|sn)\s*[:.]?\s*\d{4}",
            re.I,
        ),
    ),
    ("ho_ten", re.compile(rf"\b(?:{_SURNAMES})(?:\s+{_CAP}){{1,4}}\b")),
    (
        "ho_ten",
        re.compile(
            rf"\b(?:{'|'.join(s.upper() for s in _SURNAMES.split('|'))})(?:\s+[{_HOA}]{{2,}}){{1,4}}\b"
        ),
    ),
    ("ho_ten", re.compile(rf"(?<=\s)(?i:{_CTX})\s*[:.]?\s+({_CAP}(?:\s+{_CAP})+)")),
]
# Cụm viết hoa hợp lệ dễ bị bắt nhầm là họ tên
_SAFE = re.compile(
    r"Mai mối|Hà Nội|Cao Bằng|Hồ Chí Minh|Thái Nguyên|Thái Bình|Lâm Đồng|Hồ Sơ|Cao Huyết|Đào Tạo"
)


def scrub(text: str) -> tuple[str, list[str]]:
    """Trả về (văn bản đã che, danh sách loại PII phát hiện)."""
    text = nfc(text)
    found: list[str] = []
    for name, rx in RULES:

        def sub(m: re.Match, name: str = name) -> str:
            if name == "ho_ten" and _SAFE.search(m[0]):
                return m[0]
            found.append(name)
            if m.re.groups and m.lastindex:
                return m[0].replace(m[1], f"[{name}]")
            return f"[{name}]"

        text = rx.sub(sub, text)
    return text, list(dict.fromkeys(found))
