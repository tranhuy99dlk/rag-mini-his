# ADR-0006: Ký điện tử mô phỏng bằng ảnh chữ ký, mã PIN và mã băm

**Trạng thái:** Đề xuất · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
Học viên muốn nạp chữ ký cho nhân viên rồi ký hồ sơ theo quy trình EMR. Ảnh chữ ký chỉ là hình. Theo Luật Giao dịch điện tử 2023, chữ ký số phải có chứng thư và phát hiện được thay đổi sau khi ký; ảnh không làm được hai việc đó.

## Quyết định
Ảnh chỉ để hiển thị. Một lần ký gồm: tài khoản, mã PIN, vai trò, giờ máy chủ, mã băm SHA-256 của nội dung phiếu. Thứ tự ký đọc từ `docs/bo_tai_lieu/quy_trinh_ky.csv`. Mọi nơi hiển thị đều ghi "Chữ ký mô phỏng, không có giá trị pháp lý".

## Các phương án
| | Ảnh + PIN + mã băm (chọn) | Chỉ dán ảnh | Ký số thật qua nhà cung cấp |
|---|---|---|---|
| Độ phức tạp | Thấp | Rất thấp | Cao |
| Chi phí | Không | Không | Có phí, cần chứng thư từng người |
| Kiểm định được trợ lý | Đủ: ai ký, thứ tự, hủy ký, phát hiện sửa | Không: không biết ai ký | Đủ |
| Chạy cục bộ | Có | Có | Thường cần kết nối nhà cung cấp |

## Đánh đổi
Không dùng được cho hồ sơ thật. Đổi lại, muốn chuyển sang ký số thật chỉ thay phần "ký", giữ nguyên bảng thứ tự ký và phần tổng hợp.

## Hệ quả
- Báo cáo đề án phải gọi là "ký điện tử mô phỏng", không gọi là "ký số".
- Người có quyền vào thẳng CSDL vẫn sửa được cả nội dung lẫn mã băm. Chấp nhận được với dữ liệu tổng hợp.

## Việc cần làm
1. [x] Năm phiếu chưa thống nhất: bác sĩ thực hiện, rồi Giám đốc Bệnh viện (học viên chốt 22/12/2026).
2. [x] Chỉ ký phiếu in và biểu mẫu, không ký XML (học viên chốt 22/12/2026).
