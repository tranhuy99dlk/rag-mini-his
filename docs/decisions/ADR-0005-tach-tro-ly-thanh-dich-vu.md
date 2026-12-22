# ADR-0005: Tách trợ lý thành dịch vụ riêng, HIS gọi qua API

**Trạng thái:** Đã duyệt 22/12/2026, đã có mã nguồn · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
Học viên yêu cầu Mini-HIS và trợ lý là hai phần riêng, để ghép được với nhiều HIS. ADR-0001 chọn một chương trình duy nhất cho đơn giản. Hiện `src/api/main.py` nhúng thẳng Mini-HIS.

## Quyết định
1. Hai chương trình trong cùng một kho mã: trợ lý cổng 8001, Mini-HIS cổng 8000. `src/` không gọi mã của `minihis/`.
2. HIS gửi tình trạng hồ sơ kèm câu hỏi. Trợ lý không truy cập ngược vào HIS.
3. Gói tin chỉ nhận trường trong danh sách, không có danh tính.
4. Mỗi HIS một khóa, một Kho A. Kho B dùng chung.

Quyết định này thay phần "một tiến trình" của ADR-0001. Các phần còn lại của ADR-0001 giữ nguyên.

## Các phương án
| | HIS gửi kèm tình trạng (chọn) | Trợ lý tự hỏi API của HIS | Trợ lý đọc thẳng CSDL HIS | Giữ một chương trình |
|---|---|---|---|---|
| Độ phức tạp | Thấp | Cao: mỗi HIS một bộ hàm, phân quyền hai chiều | Trung bình | Thấp nhất |
| Rủi ro lộ dữ liệu | Thấp, HIS kiểm soát | Trung bình | Cao | Thấp |
| Ghép HIS khác | Dễ | Mỗi HIS một lần làm lại | Mỗi HIS một lần làm lại | Không ghép được |
| Trả lời về nhiều hồ sơ cùng lúc | Không | Được | Được | Được |

## Đánh đổi
Trợ lý không trả lời được "tháng này khoa nào nợ chữ ký nhiều nhất". Câu đó thuộc về báo cáo của HIS.

## Hệ quả
- Dễ hơn: thử trợ lý với HIS thứ hai, đo riêng từng phần.
- Khó hơn: phải chạy hai chương trình; `make run` cần mở cả hai.
- Xem lại khi: cần trợ lý tự tra nhiều hồ sơ.

## Việc cần làm
1. [x] Học viên duyệt `ho-so/09_API.md` (22/12/2026).
2. [x] Gỡ các chỗ dính ở mục 5 của tài liệu đó (bảy chỗ, gồm hai chỗ bổ sung).
