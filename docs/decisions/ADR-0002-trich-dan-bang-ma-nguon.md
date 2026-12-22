# ADR-0002: LLM chỉ ghi mã nguồn, phần mềm gắn trích dẫn

**Trạng thái:** Đề xuất · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
NGUYEN_TAC P3 yêu cầu mọi câu trả lời có trích dẫn đúng. SPEC 0.2 để LLM chép lại nguyên văn nhãn `[26/2025/TT-BYT – Điều 6, Khoản 8]`. Mô hình cỡ 9B có thể chép sai một chữ số, và lỗi đó rất khó nhận ra khi đọc.

## Quyết định
Mỗi đoạn ngữ cảnh có mã `[A1]`, `[B1]`. LLM chỉ được ghi mã. Phần mềm đổi mã thành nhãn chính thức sau khi bốn điều kiện đều đạt:
1. Có ít nhất một mã, và mọi mã đều tồn tại.
2. Câu hỏi lai dẫn cả nguồn A và nguồn B.
3. Mọi số hiệu văn bản trong câu trả lời có trong ngữ cảnh.
4. Mọi con số trong câu trả lời có trong ngữ cảnh hoặc câu hỏi.

Không đạt thì gọi lại một lần kèm lý do. Vẫn không đạt thì trả câu từ chối chuẩn.

## Các phương án
| | LLM chép nhãn | LLM ghi mã (chọn) | Gắn trích dẫn sau bằng độ tương đồng |
|---|---|---|---|
| Độ phức tạp | Thấp | Thấp | Trung bình |
| Chi phí | Tốn thêm token | Ít token | Thêm một lượt tính vector |
| Mở rộng | Tốt | Tốt | Tốt |
| Nguy cơ nhãn sai | Có | Không, nhãn do phần mềm ghi | Gắn nhầm nguồn gần nghĩa |

## Đánh đổi
Nhãn luôn là nhãn có thật, nhưng điều đó **không** chứng minh câu văn đúng với nguồn. Phần này vẫn phải do hai người chấm.

## Hệ quả
- Kiểm tra con số có thể chặn nhầm câu đúng (ví dụ mô hình tự cộng). Cần đo tỷ lệ chặn nhầm với model thật.
- `tests/test_generation.py` có LLM giả cố tình bịa nguồn, con số, số hiệu.

## Việc cần làm
1. [ ] Đo tỷ lệ phải gọi lại và tỷ lệ chặn nhầm trên tập dev với `qwen3.5:9b`.
