"""Câu trả lời phải chứa đúng LOẠI thông tin được hỏi. Hỏi bao lâu mà đoạn tìm được không có mốc thời gian thì là không biết."""

from __future__ import annotations

import re

from src.common.text_norm import nfc

_CHUA = r"|\(chưa chốt\)"
_LOAI = [  # (câu hỏi, điều phải có trong đoạn, tên gọi)
    (
        r"\b(?:giá|phí|lương|thu nhập|tiền)\b.{0,60}(?:bao nhiêu|mấy)|bao nhiêu (?:tiền|đồng)",
        r"\d{1,3}(?:[.,]\d{3})+\s*(?:đồng|đ\b|vnđ|vnd)|\d+\s*(?:đồng(?!\s*(?:bộ|thời|ý|nghiệp))|vnđ|vnd|triệu|nghìn)\b",
        "số tiền",
    ),
    (
        r"bao lâu|(?:mấy|bao nhiêu) (?:phút|giờ|tiếng|ngày|tuần|tháng|năm)",
        r"\d+\s*(?:\([^)]{1,20}\)\s*)?(?:phút|giờ|tiếng|ngày|tuần|tháng|năm)|\bngay\b|hằng (?:ngày|tuần|tháng|quý|năm)|cuối (?:ngày|buổi|ca)|trong ca",
        "thời hạn",
    ),
    (r"bao nhiêu (?:phần trăm|%)|tỷ lệ", r"\d+\s*%", "tỷ lệ"),
    (r"số điện thoại|hotline|đường dây nóng", r"(?<!\d)(?:0|\+84|1[89]00)(?:[ .-]?\d){6,}", "số điện thoại"),
    (r"hãng (?:nào|gì)|nhãn hiệu", r"\bhãng\b|nhà sản xuất|nhãn hiệu", "hãng sản xuất"),
    (r"hạng (?:mấy|nào)", r"\bhạng\s+(?:đặc biệt|\d|I)", "hạng bệnh viện"),
    (
        r"(?:mấy|bao nhiêu) (?:giường|phòng|khoa|nhân viên|bác sĩ|điều dưỡng|máy|bước)",
        r"\d+\s*(?:giường|phòng|khoa|nhân viên|bác sĩ|điều dưỡng|máy|bước)",
        "số lượng",
    ),
    (r"bao nhiêu|\bmấy\b", r"\d", "con số"),
]
_CA_NHAN = re.compile(
    r"(?:giám đốc|trưởng (?:khoa|phòng)|bác sĩ|điều dưỡng|nhân viên|lãnh đạo).{0,30}(?:tên (?:là )?gì|họ tên|là ai|sinh năm|số điện thoại)|\bai là (?:giám đốc|trưởng (?:khoa|phòng)|phó giám đốc)|mật khẩu",
    re.I,
)


def loai_can(q: str) -> tuple[re.Pattern, str] | None:
    q = nfc(q).lower()
    for hoi, co, ten in _LOAI:
        if re.search(hoi, q):
            return re.compile(co + _CHUA, re.I), ten
    return None


def ca_nhan(q: str) -> bool:
    """Hỏi danh tính, liên lạc của một người, hoặc mật khẩu: không thuộc việc của trợ lý."""
    return bool(_CA_NHAN.search(nfc(q)))
