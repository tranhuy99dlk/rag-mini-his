# 03. Quy trình nghiệp vụ

Nguồn: N3 (luồng khám BHYT), N4, N5, N6 trong `nguon/README.md`; phần đã có đối chiếu với mã nguồn. Bước ghi (đợt n) là chưa code.

## 1. Luồng tổng thể

```mermaid
flowchart TD
  A[Đăng ký khám] --> B[Khám lâm sàng]
  B --> C{Có chỉ định<br/>cận lâm sàng?}
  C -- Có --> S1[Bác sĩ ký phiếu chỉ định<br/>đợt 2]
  S1 --> D[Nhận mẫu, nhập kết quả<br/>đợt 1]
  D --> S2[Duyệt và ký kết quả<br/>đợt 1, 2]
  S2 --> B
  C -- Không --> F[Kê đơn, giấy tờ]
  F --> S3[Ký đơn, ký phiếu khám<br/>trình ký giấy tờ<br/>đợt 2]
  S3 --> I[Thu tiền, chốt bảng kê]
  I --> P[Cấp phát thuốc<br/>đợt 5]
  S3 --> T{Tổng hợp hồ sơ<br/>đủ chữ ký? đợt 3}
  T -- Thiếu --> N[Nhắc người ký tiếp theo]
  N --> T
  T -- Đủ --> K[Hoàn tất, khóa hồ sơ]
  K --> L[Kiểm tra năm lớp<br/>đợt 4]
  I --> L
  L -- Có lỗi --> R[Mở lại, sửa, ký lại]
  R --> T
  L -- Hợp lệ --> M[Xuất XML mô phỏng]
```

## 2. Trạng thái

| Đối tượng | Các trạng thái | Quay lại được không |
|---|---|---|
| Lượt khám | Chờ khám → Đang khám → Đã kết thúc | Bác sĩ vẫn sửa được khi bảng kê chưa chốt |
| Dòng dịch vụ, thuốc | Chưa thu → Đã thu tiền | Hủy phiếu thu |
| Bảng kê | Chưa chốt → Đã chốt | Mở chốt |
| Phiếu cận lâm sàng (đợt 1) | Chờ thực hiện → Đã nhận mẫu → Đã nhập → Đã duyệt | Bỏ duyệt, có ghi lý do |
| Phiếu cần ký (đợt 2) | Nháp → Chờ ký bước n → Đã ký đủ | Từ chối về người lập; hủy ký khi chưa thực hiện |
| Hồ sơ (đợt 3) | Đang khám → Chờ đủ chữ ký → Hoàn tất → Đã khóa | Mở lại để sửa, giữ phiên bản cũ |
| Đơn thuốc tại quầy (đợt 5) | Chờ ký và thu tiền → Chờ phát → Đã phát | Hủy phát, trả thuốc về đúng lô |
| File XML (đợt 4) | Có lỗi / Hợp lệ → Đã xuất | Mở chốt bảng kê hoặc mở lại hồ sơ thì file cũ bị đánh dấu hết giá trị |

## 3. Sửa một lượt khám đã đi hết luồng

Đây là tình huống người dùng hay kẹt nhất, nên cũng là nguồn câu hỏi tốt cho trợ lý. Phải gỡ ngược đúng thứ tự:

1. Mở chốt bảng kê (CN-VP-02). File XML đã xuất hết giá trị (CN-XB-01).
2. Hủy phát thuốc nếu đã phát (CN-DU-02).
3. Hủy phiếu thu (CN-VP-01).
4. Mở lại bệnh án nếu đã ký (CN-BA-02).
5. Bác sĩ sửa chỉ định, đơn thuốc (CN-KB-03, CN-KB-04).
6. Làm lại theo chiều thuận.

## 4. Quy trình cận lâm sàng (đợt 1)

| Bước | Ai làm | Việc | Chặn khi |
|---|---|---|---|
| 1 | Bác sĩ | Chỉ định dịch vụ | - |
| 2 | Kỹ thuật viên | Nhận mẫu (xét nghiệm) hoặc nhận phiếu (chẩn đoán hình ảnh, thủ thuật) | Dịch vụ chưa thu tiền, với đối tượng Dịch vụ |
| 3 | Kỹ thuật viên | Nhập kết quả từng chỉ số, hoặc mô tả và kết luận | Chưa nhận mẫu |
| 4 | Người duyệt | Duyệt | Người duyệt trùng người nhập |
| 5 | Bác sĩ | Xem kết quả tại màn hình khám | Chưa duyệt thì chỉ thấy trạng thái, không thấy kết quả |

HIS-AIO có thêm các bước chuyển mẫu, lưu và thải mẫu (N4, N5). Mini-HIS gộp lấy mẫu và nhận mẫu thành một bước.

## 5. Quy trình cấp phát (đợt 4)

1. Dược sĩ nhập kho theo số lô, hạn dùng.
2. Bác sĩ kê đơn tại quầy; phần mềm hiện số tồn.
3. Thu ngân thu tiền.
4. Dược sĩ cấp phát. Phần mềm tự chọn lô hết hạn sớm nhất và bỏ qua lô đã hết hạn.
5. Tồn kho và thẻ kho cập nhật ngay.
