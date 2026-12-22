"""Định tuyến truy vấn theo luật: A (thao tác phần mềm) | B (pháp quy, BHYT) | AB (lai) | auto (không rõ)."""

from __future__ import annotations

import re

from src.common.text_norm import doc_refs, nfc, strip_accents

_B = r"""bhyt|bảo hiểm y tế|bhxh|bảo hiểm xã hội|xuất toán|giám định|quỹ bảo hiểm|thông tư|nghị định|quyết định số|luật|pháp lý|căn cứ|
quy định|theo quy|điều khoản|phụ lục|hiệu lực|xml|chỉ tiêu|bộ y tế|mẫu số|tối đa bao nhiêu ngày|được phép|thẩm quyền|bắt buộc phải ghi|chuẩn dữ liệu"""
_A = r"""màn hình|phần mềm|\bhis\b|\bemr\b|nút|menu|bấm|nhấn|chọn ô|\btab\b|thao tác|báo lỗi|cảnh báo|thông báo|không hiện|không thấy|không sửa được|
không xóa được|không lưu được|không bấm được|không chọn được|\bin phiếu|đăng nhập|nhập ở đâu|vào đâu|ở đâu trên|các bước|bước nào|hướng dẫn sử dụng|
làm sao để|cách (?:đăng ký|tạo|thêm|sửa|xóa|hủy|thu|in|chốt|gọi|tìm|đặt|nhập|kê khai|chỉ định|lưu|dùng|chọn|xem|chuyển|kiểm tra|khóa|bật|tắt|gửi|kết thúc|kê đơn)|
bảng kê|\b(?:bk|ui|dt|nb|xm)-\d{2}\b|qt-(?:[a-z]+-)?\d|
chữ ký|ký số|ký điện tử|trình ký|hủy ký|ký duyệt|ký thay|ký lại|ai ký|người ký|ký tiếp|chưa ký|đính chính|(?:kiểm tra|hoàn tất|khóa|đếm) hồ sơ|hồ sơ (?:này|bị|còn|cần|thiếu|đang|chưa|không)|sửa bệnh án|\bxml\b|trường dữ liệu"""
_XML_FIELD = re.compile(r"\b[A-Z]{1,}(?:_[A-Z0-9]+)+\b")


def _rx(s: str) -> re.Pattern:
    s = s.replace("\n", "")
    return re.compile(s + "|" + strip_accents(s), re.I)


RX_A, RX_B = _rx(_A), _rx(_B)


def route(question: str) -> tuple[str, dict]:
    q = nfc(question)
    a = sorted({m[0].lower() for m in RX_A.finditer(q)})
    b = sorted({m[0].lower() for m in RX_B.finditer(q)})
    fields = _XML_FIELD.findall(
        q
    )  # trường XML: Bộ 2 (kho A) có bản mới hơn bảng QĐ 130 trong kho B, nên tìm cả hai
    a += fields
    b += [f"{k}:{n}" for k, n, _ in doc_refs(q)] + fields
    r = "AB" if a and b else "A" if a else "B" if b else "auto"
    return r, {"A": a, "B": b}


# Câu hỏi chuyên môn lâm sàng: ngoài phạm vi, luôn từ chối khi không gắn với thao tác phần mềm hay quy định
_CLIN = _rx(r"""liều .{0,40}(?:kg|trẻ|người lớn|tuổi|bao nhiêu)|phác đồ|(?:thuốc|cách) nào tốt|nên (?:uống|dùng|tiêm) thuốc|điều trị .{0,40}(?:thế nào|ra sao|bằng gì)|có cần (?:chụp|mổ|xét nghiệm|nhập viện)|
bị bệnh gì|chẩn đoán (?:là )?gì""")


def clinical(question: str, rt: str) -> bool:
    return rt == "auto" and bool(_CLIN.search(nfc(question)))
