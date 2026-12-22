# Kho hồ sơ dự án Mini-HIS

Mọi thông tin về phạm vi, yêu cầu, tài liệu nằm ở đây. Khi cần biết "làm gì, vì sao", đọc thư mục này trước, đọc mã nguồn sau.

| File | Trả lời câu hỏi | Sửa khi nào |
|---|---|---|
| `01_PHAM_VI.md` | Làm gì, không làm gì, đợt nào | **Bắt đầu mọi thay đổi ở đây** |
| `02_YEU_CAU.md` | Mỗi chức năng phải làm được gì, khi nào coi là xong | Sau khi đổi phạm vi |
| `03_QUY_TRINH.md` | Người bệnh và hồ sơ đi qua các bước nào | Khi đổi luồng nghiệp vụ |
| `04_DU_LIEU.md` | Lưu gì, ánh xạ XML thế nào | Khi thêm bảng, trường |
| `05_TESTCASE.md` | Kiểm tra thế nào | Khi đổi yêu cầu |
| `06_CAU_HINH.md` | Muốn thay một bộ phận thì sửa ở đâu | Khi thêm lựa chọn |
| `09_API.md` | Trợ lý và HIS nói chuyện với nhau thế nào | Khi thêm một HIS hoặc đổi dữ liệu trao đổi |
| `../docs/bo_tai_lieu/` | Bộ 1 ký số, Bộ 2 kiểm tra XML, kèm hai bảng CSV | Khi quy trình ký hoặc quy định đổi |
| `07_NHAT_KY.md` | Phạm vi đã đổi những gì, vì sao | Tự ghi khi chốt |
| `nguon/` | Tài liệu gốc bạn thu thập | Khi có tài liệu mới |

## Quy trình đổi phạm vi

1. Sửa bảng chức năng trong `01_PHAM_VI.md`, hoặc bỏ tài liệu mới vào `nguon/`.
2. Chạy `make pham-vi`. Lệnh này liệt kê chức năng đã đổi, tài liệu mới, và những file phải xem lại. Lệnh **không tự sửa** gì.
3. Sửa các file được liệt kê. Có thể nhờ AI: *"Chạy make pham-vi rồi cập nhật các tài liệu bị ảnh hưởng, chưa sửa code."*
4. Duyệt tài liệu, rồi mới nhờ AI sửa code.
5. Chạy `make test`. Đạt thì chốt: `make pham-vi-chot LY_DO="thêm trả kết quả xét nghiệm"`.

`make test` báo lỗi khi tài liệu lệch với bảng phạm vi, ví dụ chức năng "làm" mà chưa có yêu cầu hoặc testcase.
