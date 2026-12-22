# HƯỚNG DẪN SỬ DỤNG Mini-HIS

Phiên bản 0.2, dùng cho Mini-HIS 0.2. Mini-HIS là phần mềm phòng khám giả lập phục vụ nghiên cứu, chỉ có dữ liệu tổng hợp, không dùng cho khám chữa bệnh.

Quy ước: chữ đậm là tên màn hình, tab, nút, ô nhập đúng như trên phần mềm. [CẦN XÁC NHẬN] đánh dấu chỗ chưa chắc chắn.

## PHẦN 1. Tiếp đón

### QT-SIM-1.1. Đăng ký khám cho người bệnh mới

| Mục đích | Tạo người bệnh mới và cấp số thứ tự khám. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Đăng ký khám |
| Điều kiện trước | Người bệnh chưa có mã trong hệ thống. |

**Các bước thực hiện**

1. Vào **Đăng ký khám**.
2. Ở khung **Người bệnh mới**, nhập **Họ và tên**, **Ngày sinh**, **Giới tính**, **Điện thoại**, **Nơi cư trú**; trẻ em nhập thêm **Người nhà**.
3. Chọn **Đối tượng**: BHYT hoặc Dịch vụ. Nếu là BHYT, nhập **Số thẻ BHYT**, **Giá trị từ**, **Giá trị đến**.
4. Chọn **Dịch vụ khám** và **Phòng khám**, nhập **Lý do khám**.
5. Bấm **Lưu đăng ký**.

**Kết quả mong đợi:** Phiếu đăng ký khám hiện ra kèm số thứ tự.

**Lưu ý:** Họ và tên, Ngày sinh là ô bắt buộc.

### QT-SIM-1.2. Tiếp nhận lại người bệnh cũ

| Mục đích | Đăng ký khám cho người bệnh đã có mã, không tạo trùng. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Đăng ký khám |
| Điều kiện trước | Người bệnh đã từng khám. |

**Các bước thực hiện**

1. Vào **Đăng ký khám**.
2. Ở khung **Tìm người bệnh cũ**, nhập mã, họ tên hoặc điện thoại rồi bấm **Tìm kiếm**.
3. Bấm **Chọn** ở đúng người bệnh; thông tin hành chính và thẻ BHYT gần nhất tự điền.
4. Kiểm tra lại **Giá trị đến** của thẻ, sửa nếu người bệnh có thẻ mới.
5. Chọn **Dịch vụ khám**, **Phòng khám** rồi bấm **Lưu đăng ký**.

**Kết quả mong đợi:** Lượt khám mới gắn với mã người bệnh cũ.

**Lưu ý:** Luôn tìm trước khi tạo mới để tránh một người có hai mã.

### QT-SIM-1.3. Đăng ký khám BHYT

| Mục đích | Nhập thẻ BHYT và để phần mềm lấy mức hưởng. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Đăng ký khám |
| Điều kiện trước | Người bệnh có thẻ BHYT. |

**Các bước thực hiện**

1. Chọn **Đối tượng** là BHYT.
2. Nhập **Số thẻ BHYT** đủ 15 ký tự; ký tự thứ ba là mã quyền lợi, phần mềm dùng để lấy mức hưởng.
3. Nhập **Giá trị từ** và **Giá trị đến** đúng như trên thẻ.
4. Bấm **Lưu đăng ký**.
5. Nếu có cảnh báo thẻ không còn giá trị tại ngày khám, xử lý theo QT-SIM-7.3 trước khi chốt bảng kê.

**Kết quả mong đợi:** Lượt khám có đối tượng BHYT kèm mức hưởng.

**Lưu ý:** Mức hưởng trong Mini-HIS là giả lập, lấy theo mã quyền lợi trên thẻ.

### QT-SIM-1.4. Xem phiếu đăng ký khám

| Mục đích | Xem lại số thứ tự và phòng khám. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Danh sách tiếp đón |
| Điều kiện trước | Lượt khám đã đăng ký. |

**Các bước thực hiện**

1. Vào **Danh sách tiếp đón**, tìm người bệnh.
2. Bấm **Xem phiếu**.

**Kết quả mong đợi:** Phiếu đăng ký khám hiện số thứ tự, phòng khám, đối tượng.

### QT-SIM-1.5. Tìm người bệnh trong danh sách tiếp đón

| Mục đích | Tra cứu lượt tiếp đón theo ngày. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Danh sách tiếp đón |
| Điều kiện trước | Không có. |

**Các bước thực hiện**

1. Vào **Danh sách tiếp đón**.
2. Chọn **Ngày khám**, nhập **Mã hoặc họ tên**.
3. Bấm **Tìm kiếm**.

**Kết quả mong đợi:** Danh sách chỉ còn các lượt khớp điều kiện.

### QT-SIM-1.6. Sửa đối tượng và hạn thẻ BHYT

| Mục đích | Cập nhật hạn thẻ hoặc chuyển đối tượng BHYT sang Dịch vụ và ngược lại. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Danh sách tiếp đón |
| Điều kiện trước | Bảng kê của lượt khám chưa chốt. |

**Các bước thực hiện**

1. Vào **Danh sách tiếp đón**, tìm người bệnh, bấm **Sửa**.
2. Để cập nhật thẻ: sửa **Giá trị từ**, **Giá trị đến** theo thẻ mới.
3. Để chuyển đối tượng: đổi **Đối tượng** sang Dịch vụ hoặc BHYT.
4. Bấm **Lưu thay đổi**.

**Kết quả mong đợi:** Thông tin mới được lưu. Khi chuyển sang Dịch vụ, các dòng chưa thu tiền tự bỏ đánh dấu BHYT chi trả.

**Lưu ý:** Dòng đã thu tiền không tự đổi: thu ngân phải hủy phiếu thu trước (QT-SIM-5.4).

### QT-SIM-1.7. Chỉ định thêm dịch vụ từ tiếp đón

| Mục đích | Thêm cận lâm sàng hoặc khoản thu khác ngay tại tiếp đón. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Danh sách tiếp đón |
| Điều kiện trước | Lượt khám đã đăng ký. |

**Các bước thực hiện**

1. Vào **Danh sách tiếp đón**, tìm người bệnh.
2. Bấm **Chỉ định thêm**.
3. Chọn **Dịch vụ**, nhập **Số lượng**, bấm **Thêm dịch vụ**.

**Kết quả mong đợi:** Dịch vụ nằm trong danh sách đã chỉ định, trạng thái Chưa thu.

### QT-SIM-1.8. Đặt hẹn khám

| Mục đích | Đặt lịch hẹn cho khách hàng đã có mã. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Hẹn khám |
| Điều kiện trước | Khách hàng đã có mã; khách mới phải tạo ở Đăng ký khám trước. |

**Các bước thực hiện**

1. Vào **Hẹn khám**, nhập mã hoặc họ tên, bấm **Tìm kiếm**.
2. Chọn **Khách hàng**, **Ngày hẹn**, **Phòng khám**, nhập **Ghi chú** nếu cần.
3. Bấm **Đặt hẹn**.

**Kết quả mong đợi:** Lịch hẹn xuất hiện trong Danh sách hẹn, trạng thái Đã hẹn.

**Lưu ý:** Ngày hẹn không được trước ngày làm việc.

### QT-SIM-1.9. Tiếp nhận người bệnh đến theo hẹn

| Mục đích | Chuyển lịch hẹn thành lượt khám. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Hẹn khám |
| Điều kiện trước | Lịch hẹn ở trạng thái Đã hẹn. |

**Các bước thực hiện**

1. Vào **Hẹn khám**, tìm dòng hẹn trong **Danh sách hẹn**.
2. Bấm **Tiếp nhận**; màn hình Đăng ký khám mở ra với thông tin đã điền.
3. Kiểm tra thẻ BHYT, chọn **Dịch vụ khám**, bấm **Lưu đăng ký**.

**Kết quả mong đợi:** Lượt khám được tạo và lịch hẹn chuyển sang Đã đến.

### QT-SIM-1.10. Hủy hẹn khám

| Mục đích | Hủy lịch hẹn khi khách không đến. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Tiếp đón > Hẹn khám |
| Điều kiện trước | Lịch hẹn ở trạng thái Đã hẹn. |

**Các bước thực hiện**

1. Vào **Hẹn khám**, tìm dòng hẹn.
2. Bấm **Hủy hẹn**.

**Kết quả mong đợi:** Lịch hẹn chuyển sang Đã hủy.

**Lưu ý:** Không khôi phục được lịch đã hủy; đặt hẹn mới nếu cần.

## PHẦN 2. Khám bệnh

### QT-SIM-2.1. Gọi khám

| Mục đích | Bắt đầu khám cho người bệnh đang chờ. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Danh sách khám |
| Điều kiện trước | Lượt khám ở trạng thái Chờ khám. |

**Các bước thực hiện**

1. Vào **Danh sách khám**, chọn **Phòng khám**, bấm **Lọc**.
2. Bấm **Gọi khám** ở người bệnh có số thứ tự kế tiếp.

**Kết quả mong đợi:** Lượt khám chuyển sang Đang khám và màn hình Khám lâm sàng mở ra.

### QT-SIM-2.2. Mở lại lượt khám

| Mục đích | Xem hoặc sửa lượt khám đang khám hoặc đã kết thúc. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Danh sách khám |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Vào **Danh sách khám**, lọc theo **Ngày khám** hoặc **Trạng thái**.
2. Bấm **Mở lượt khám**.

**Kết quả mong đợi:** Màn hình Khám lâm sàng của lượt khám mở ra.

**Lưu ý:** Nếu bảng kê đã chốt thì chỉ xem được; muốn sửa phải mở chốt (QT-SIM-5.8).

### QT-SIM-2.3. Nhập sinh hiệu và bệnh sử

| Mục đích | Ghi mạch, nhiệt độ, huyết áp, cân nặng và bệnh sử. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Khám lâm sàng |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Ở khung **Thông tin khám**, nhập **Mạch**, **Nhiệt độ**, **Huyết áp**, **Cân nặng (kg)**.
2. Nhập **Bệnh sử** và **Diễn giải chẩn đoán**.
3. Bấm **Lưu**.

**Kết quả mong đợi:** Thông tin khám được lưu.

**Lưu ý:** Trẻ dưới 72 tháng tuổi bắt buộc có cân nặng trước khi kê đơn.

### QT-SIM-2.4. Nhập chẩn đoán theo ICD-10

| Mục đích | Thêm chẩn đoán chính và chẩn đoán kèm theo. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Khám lâm sàng |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Ở khung **Chẩn đoán**, gõ mã hoặc tên bệnh vào ô **Mã ICD-10** rồi chọn trong gợi ý.
2. Tick **Chẩn đoán chính** nếu là bệnh chính; bỏ tick nếu là bệnh kèm theo.
3. Bấm **Thêm chẩn đoán**.

**Kết quả mong đợi:** Mã bệnh nằm trong bảng với loại Chẩn đoán chính hoặc Kèm theo.

**Lưu ý:** Mỗi lượt khám chỉ có một chẩn đoán chính; thêm chẩn đoán chính mới thì mã cũ chuyển thành kèm theo.

### QT-SIM-2.5. Đổi hoặc xóa chẩn đoán

| Mục đích | Sửa mã bệnh nhập sai. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Khám lâm sàng |
| Điều kiện trước | Bảng kê chưa chốt. |

**Các bước thực hiện**

1. Ở khung **Chẩn đoán**, bấm **Xóa** ở mã sai.
2. Thêm lại mã đúng theo QT-SIM-2.4.
3. Để đổi một mã kèm theo thành chẩn đoán chính: chọn lại chính mã đó, tick **Chẩn đoán chính**, bấm **Thêm chẩn đoán**.

**Kết quả mong đợi:** Bảng chẩn đoán chỉ còn mã đúng.

### QT-SIM-2.6. Kết thúc khám

| Mục đích | Chọn xử trí và hoàn tất lượt khám. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Khám lâm sàng |
| Điều kiện trước | Đã có chẩn đoán chính. |

**Các bước thực hiện**

1. Chọn **Xử trí**: Hẹn tái khám, Chuyển phòng, Chuyển viện hoặc Kê toa cho về.
2. Bấm **Kết thúc khám**.

**Kết quả mong đợi:** Lượt khám chuyển sang Đã kết thúc.

**Lưu ý:** Thiếu xử trí hoặc thiếu chẩn đoán chính thì phần mềm chặn và báo mã BK-07, BK-01.

### QT-SIM-2.7. Xem lịch sử khám

| Mục đích | Xem các lần khám trước của người bệnh tại phòng khám. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Khám lâm sàng |
| Điều kiện trước | Người bệnh đã từng khám. |

**Các bước thực hiện**

1. Kéo xuống khung **Lịch sử khám**.
2. Bấm **Xem** ở lần khám cần xem.

**Kết quả mong đợi:** Lượt khám cũ mở ra ở chế độ xem nếu bảng kê đã chốt.

## PHẦN 3. Chỉ định dịch vụ và đơn thuốc

### QT-SIM-3.1. Chỉ định dịch vụ kỹ thuật

| Mục đích | Chỉ định xét nghiệm, chẩn đoán hình ảnh, thủ thuật hoặc thu khác. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chỉ định dịch vụ |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Mở tab **Chỉ định dịch vụ**.
2. Ở khung **Thêm chỉ định**, chọn **Dịch vụ**, nhập **Số lượng**.
3. Bấm **Thêm dịch vụ**.

**Kết quả mong đợi:** Dịch vụ xuất hiện trong bảng Dịch vụ đã chỉ định, trạng thái Chưa thu.

**Lưu ý:** Dịch vụ trong danh mục BHYT của người bệnh BHYT tự được đánh dấu BHYT chi trả.

### QT-SIM-3.2. Chỉ định theo mẫu

| Mục đích | Thêm nhanh một nhóm dịch vụ hay dùng. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chỉ định dịch vụ |
| Điều kiện trước | Đã có mẫu chỉ định. |

**Các bước thực hiện**

1. Mở tab **Chỉ định dịch vụ**.
2. Chọn **Mẫu chỉ định**, bấm **Dùng mẫu**.

**Kết quả mong đợi:** Tất cả dịch vụ trong mẫu được thêm vào lượt khám.

### QT-SIM-3.3. Bỏ đánh dấu BHYT chi trả cho dịch vụ

| Mục đích | Chuyển một dịch vụ sang người bệnh tự trả, ví dụ dịch vụ ngoài danh mục BHYT. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chỉ định dịch vụ |
| Điều kiện trước | Dịch vụ ở trạng thái Chưa thu. |

**Các bước thực hiện**

1. Mở tab **Chỉ định dịch vụ**, tìm dòng dịch vụ.
2. Bỏ tick cột **BHYT chi trả**.
3. Bấm **Lưu dòng**.

**Kết quả mong đợi:** Dịch vụ tính toàn bộ cho người bệnh.

**Lưu ý:** Nếu dòng đã thu tiền, phần mềm báo UI-01; nhờ thu ngân hủy phiếu thu trước (QT-SIM-5.4).

### QT-SIM-3.4. Cập nhật giá dịch vụ theo khung giá

| Mục đích | Đưa đơn giá về đúng khung giá còn hiệu lực tại ngày khám. |
| --- | --- |
| Vai trò | Bác sĩ, Quản trị |
| Menu | Khám bệnh > Chỉ định dịch vụ |
| Điều kiện trước | Dịch vụ ở trạng thái Chưa thu. |

**Các bước thực hiện**

1. Mở tab **Chỉ định dịch vụ**, tìm dòng bị báo lệch giá.
2. Bấm **Cập nhật giá**.

**Kết quả mong đợi:** Đơn giá đổi theo khung giá hiện hành.

### QT-SIM-3.5. Xóa chỉ định dịch vụ

| Mục đích | Bỏ dịch vụ chỉ định nhầm. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chỉ định dịch vụ |
| Điều kiện trước | Dịch vụ ở trạng thái Chưa thu, bảng kê chưa chốt. |

**Các bước thực hiện**

1. Mở tab **Chỉ định dịch vụ**.
2. Bấm **Xóa** ở dòng cần bỏ.

**Kết quả mong đợi:** Dịch vụ không còn trong lượt khám.

**Lưu ý:** Không xóa được dòng đã thu tiền.

### QT-SIM-3.6. Kê đơn thuốc tại quầy

| Mục đích | Kê thuốc cấp tại phòng khám, có tính tiền. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Mở tab **Đơn thuốc**, ở khung **Kê thuốc** chọn **Thuốc**.
2. Chọn **Loại đơn** là Tại quầy.
3. Nhập **Liều mỗi lần**, **Số lần/ngày**, **Số ngày**.
4. Chọn cách dùng ở **Sổ tay thuốc (cách dùng)**.
5. Bấm **Thêm thuốc**.

**Kết quả mong đợi:** Thuốc vào bảng Thuốc đã kê, số lượng tự tính.

**Lưu ý:** Phần mềm chặn nếu thiếu liều dùng (DT-01), quá số ngày (DT-02) hoặc trẻ chưa có cân nặng (DT-03).

### QT-SIM-3.7. Kê đơn thuốc mua ngoài

| Mục đích | Kê thuốc người bệnh tự mua bên ngoài, không tính tiền tại phòng khám. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Mở tab **Đơn thuốc**, chọn **Thuốc**.
2. Chọn **Loại đơn** là Mua ngoài.
3. Nhập liều dùng, số lần, số ngày rồi bấm **Thêm thuốc**.
4. Kiểm tra cột **Tính tiền** của dòng thuốc không được tick.

**Kết quả mong đợi:** Thuốc có trong đơn nhưng không vào bảng kê chi phí.

### QT-SIM-3.8. Kê đơn trên 30 ngày

| Mục đích | Kê thuốc dài ngày cho bệnh thuộc danh mục được kê trên 30 ngày. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Chẩn đoán thuộc Phụ lục VII của thông tư về kê đơn ngoại trú. |

**Các bước thực hiện**

1. Mở tab **Đơn thuốc**, chọn thuốc và nhập liều dùng.
2. Nhập **Số ngày** lớn hơn 30, tối đa 90.
3. Tick **Bệnh thuộc Phụ lục VII**.
4. Bấm **Thêm thuốc**.

**Kết quả mong đợi:** Thuốc được lưu với số ngày trên 30.

**Lưu ý:** Phần mềm không tự đối chiếu mã bệnh với Phụ lục VII; bác sĩ chịu trách nhiệm xác nhận.

### QT-SIM-3.9. Dùng lại đơn thuốc cũ

| Mục đích | Chép thuốc từ một đơn trước của cùng người bệnh. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Người bệnh có đơn cũ. |

**Các bước thực hiện**

1. Mở tab **Đơn thuốc**, chọn **Đơn thuốc cũ**.
2. Bấm **Dùng lại đơn cũ**.
3. Kiểm tra lại từng thuốc và số ngày.

**Kết quả mong đợi:** Các thuốc đạt quy tắc kê đơn được thêm vào đơn hiện tại; thuốc không đạt bị bỏ qua và có thông báo số lượng.

### QT-SIM-3.10. Bỏ tính tiền hoặc bỏ BHYT chi trả cho dòng thuốc

| Mục đích | Sửa dòng thuốc mua ngoài đang tính tiền hoặc thuốc ngoài danh mục BHYT. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Dòng thuốc ở trạng thái Chưa thu. |

**Các bước thực hiện**

1. Mở tab **Đơn thuốc**, tìm dòng thuốc.
2. Bỏ tick **Tính tiền** hoặc **BHYT chi trả**.
3. Bấm **Lưu dòng**.

**Kết quả mong đợi:** Bảng kê chi phí được tính lại.

### QT-SIM-3.11. Xóa thuốc khỏi đơn

| Mục đích | Bỏ thuốc kê nhầm. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Dòng thuốc ở trạng thái Chưa thu. |

**Các bước thực hiện**

1. Mở tab **Đơn thuốc**.
2. Bấm **Xóa** ở dòng thuốc.

**Kết quả mong đợi:** Thuốc không còn trong đơn.

**Lưu ý:** Muốn sửa liều dùng thì xóa dòng cũ rồi kê lại.

## PHẦN 4. Chuyển viện và nghỉ hưởng BHXH

### QT-SIM-4.1. Lập giấy nghỉ hưởng BHXH

| Mục đích | Ghi số ngày nghỉ và xem trước giấy chứng nhận nghỉ việc hưởng BHXH. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chuyển viện, nghỉ hưởng BHXH |
| Điều kiện trước | Đã có chẩn đoán. |

**Các bước thực hiện**

1. Mở tab **Chuyển viện, nghỉ hưởng BHXH**.
2. Ở khung **Nghỉ hưởng BHXH**, nhập **Số ngày nghỉ**, **Từ ngày**, **Đơn vị làm việc**.
3. Bấm **Lưu giấy nghỉ**.
4. Bấm **Xem trước giấy nghỉ** để kiểm tra.

**Kết quả mong đợi:** Giấy hiện số ngày nghỉ, ngày bắt đầu, ngày kết thúc và chẩn đoán.

**Lưu ý:** Mỗi lần cấp không quá 30 ngày trong Mini-HIS; vượt quá thì báo NB-01. Phần mềm chưa có ngoại lệ cho các trường hợp được nghỉ dài hơn.

### QT-SIM-4.2. Lập giấy chuyển viện

| Mục đích | Ghi nơi chuyển đến và lý do chuyển. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chuyển viện, nghỉ hưởng BHXH |
| Điều kiện trước | Đã gọi khám. |

**Các bước thực hiện**

1. Mở tab **Chuyển viện, nghỉ hưởng BHXH**.
2. Ở khung **Chuyển viện**, nhập **Nơi chuyển đến**, **Lý do chuyển**.
3. Bấm **Lưu giấy chuyển**, sau đó bấm **Xem trước giấy chuyển**.

**Kết quả mong đợi:** Giấy chuyển viện mô phỏng hiện ra.

**Lưu ý:** Nhớ chọn Xử trí là Chuyển viện khi kết thúc khám.

## PHẦN 5. Viện phí

### QT-SIM-5.1. Thu tiền

| Mục đích | Thu các khoản người bệnh phải trả. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Thu tiền |
| Điều kiện trước | Lượt khám có khoản Chưa thu. |

**Các bước thực hiện**

1. Vào **Thu tiền**, tìm người bệnh ở **Danh sách thu phí**, bấm **Chọn**.
2. Đối chiếu cột **BHYT chi trả** và **Người bệnh trả**.
3. Bấm nút **Thu tiền**.

**Kết quả mong đợi:** Phiếu thu được tạo, các dòng chuyển sang Đã thu tiền.

**Lưu ý:** Sau khi thu, bác sĩ không sửa hay xóa được các dòng này nữa.

### QT-SIM-5.2. Thu tạm ứng

| Mục đích | Thu trước một khoản tiền. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Thu tiền |
| Điều kiện trước | Đã chọn người bệnh. |

**Các bước thực hiện**

1. Vào **Thu tiền**, bấm **Chọn** ở người bệnh.
2. Nhập **Số tiền tạm ứng**, bấm **Thu tạm ứng**.

**Kết quả mong đợi:** Phiếu loại Tạm ứng nằm trong bảng Phiếu thu.

**Lưu ý:** [CẦN XÁC NHẬN] Mini-HIS chưa tự trừ tạm ứng vào số còn phải thu.

### QT-SIM-5.3. Xem phiếu thu của lượt khám

| Mục đích | Kiểm tra các phiếu đã thu. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Thu tiền |
| Điều kiện trước | Đã thu tiền hoặc tạm ứng. |

**Các bước thực hiện**

1. Vào **Thu tiền**, bấm **Chọn** ở người bệnh.
2. Xem bảng **Phiếu thu**: số phiếu, loại, số tiền, thu ngân, thời điểm.

**Kết quả mong đợi:** Thấy đủ các phiếu, kể cả phiếu đã hủy.

### QT-SIM-5.4. Hủy phiếu thu

| Mục đích | Hủy phiếu thu để bác sĩ sửa lại chỉ định hoặc đơn thuốc đã thu tiền. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Thu tiền |
| Điều kiện trước | Bảng kê chưa chốt. |

**Các bước thực hiện**

1. Vào **Thu tiền**, bấm **Chọn** ở người bệnh.
2. Ở bảng **Phiếu thu**, bấm **Hủy phiếu thu** ở phiếu cần hủy.
3. Báo bác sĩ sửa chỉ định hoặc đơn thuốc.
4. Thu lại tiền theo QT-SIM-5.1.

**Kết quả mong đợi:** Phiếu chuyển sang Đã hủy, các dòng trong phiếu trở về Chưa thu.

**Lưu ý:** Nếu bảng kê đã chốt phải mở chốt trước (QT-SIM-5.8).

### QT-SIM-5.5. Kiểm tra bảng kê

| Mục đích | Phát hiện lỗi trước khi chốt chi phí. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Lượt khám đã kết thúc. |

**Các bước thực hiện**

1. Vào **Kiểm tra bảng kê**, bấm **Chọn** ở lượt khám.
2. Bấm **Kiểm tra**.
3. Đọc từng lỗi: mã lỗi, cách xử lý, căn cứ.
4. Bấm **Mở lượt khám** hoặc **Mở thu tiền** để sửa, rồi kiểm tra lại.

**Kết quả mong đợi:** Hiện dòng Bảng kê không còn lỗi.

### QT-SIM-5.6. Chốt bảng kê

| Mục đích | Khóa chi phí của lượt khám. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Bảng kê không còn lỗi và đã thu đủ tiền. |

**Các bước thực hiện**

1. Vào **Kiểm tra bảng kê**, bấm **Chọn** ở lượt khám.
2. Bấm **Kiểm tra** để chắc chắn không còn lỗi.
3. Bấm **Chốt bảng kê**.

**Kết quả mong đợi:** Bảng kê ở trạng thái Đã chốt, lượt khám không sửa được nữa.

**Lưu ý:** Còn lỗi hoặc còn khoản chưa thu thì phần mềm không cho chốt.

### QT-SIM-5.7. Kê khai dịch vụ đúng phạm vi BHYT trước khi chốt

| Mục đích | Kiểm tra dịch vụ, thuốc trong và ngoài danh mục BHYT để bảng kê không bị lỗi. |
| --- | --- |
| Vai trò | Bác sĩ, Thu ngân |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Người bệnh thuộc đối tượng BHYT. |

**Các bước thực hiện**

1. Bác sĩ mở tab **Chỉ định dịch vụ**, xem nhãn ngoài danh mục BHYT cạnh tên dịch vụ.
2. Với dịch vụ ngoài danh mục, bỏ tick **BHYT chi trả** rồi bấm **Lưu dòng**; dịch vụ trong danh mục thì giữ tick.
3. Làm tương tự với thuốc ở tab **Đơn thuốc**.
4. Thu ngân vào **Kiểm tra bảng kê**, bấm **Kiểm tra** và xử lý hết các mã BK trước khi bấm **Chốt bảng kê**.

**Kết quả mong đợi:** Bảng kê chỉ đề nghị BHYT chi trả các khoản trong phạm vi được hưởng.

**Căn cứ:** 130/QĐ-BYT (bảng chỉ tiêu có đính chính, sửa đổi) – Bảng 3, PHAM_VI

### QT-SIM-5.8. Mở chốt bảng kê

| Mục đích | Cho phép sửa lại lượt khám đã chốt. |
| --- | --- |
| Vai trò | Thu ngân, Quản trị |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Bảng kê ở trạng thái Đã chốt. |

**Các bước thực hiện**

1. Vào **Kiểm tra bảng kê**, bấm **Chọn** ở lượt khám đã chốt.
2. Bấm **Mở chốt**.

**Kết quả mong đợi:** Lượt khám sửa được trở lại.

**Lưu ý:** Sau khi sửa phải kiểm tra và chốt lại.

## PHẦN 6. Danh mục, cấu hình và hỗ trợ

### QT-SIM-6.1. Tra cứu danh mục dịch vụ, thuốc

| Mục đích | Xem giá và tình trạng thuộc danh mục BHYT. |
| --- | --- |
| Vai trò | Quản trị |
| Menu | Hệ thống > Danh mục và cấu hình |
| Điều kiện trước | Không có. |

**Các bước thực hiện**

1. Vào **Danh mục và cấu hình**, chọn tab **Dịch vụ** hoặc **Thuốc vật tư**.
2. Nhập **Tên hoặc mã**, bấm **Tìm kiếm**.

**Kết quả mong đợi:** Cột Danh mục BHYT cho biết Trong danh mục hoặc Ngoài danh mục.

### QT-SIM-6.2. Cập nhật giá dịch vụ hoặc thuốc

| Mục đích | Khai báo giá mới, có hiệu lực từ ngày làm việc hiện tại. |
| --- | --- |
| Vai trò | Quản trị |
| Menu | Hệ thống > Danh mục và cấu hình |
| Điều kiện trước | Có quyết định giá mới. |

**Các bước thực hiện**

1. Vào **Danh mục và cấu hình**, chọn tab **Dịch vụ** hoặc **Thuốc vật tư**.
2. Nhập **Giá mới** ở dòng cần đổi.
3. Bấm **Lưu giá**.

**Kết quả mong đợi:** Giá hiện hành đổi theo giá mới; giá cũ vẫn giữ cho các ngày trước.

**Lưu ý:** Lượt khám trong ngày đã chỉ định theo giá cũ sẽ báo BK-05, cần cập nhật giá theo QT-SIM-3.4.

### QT-SIM-6.3. Khóa hoặc mở khóa dịch vụ, thuốc

| Mục đích | Ngừng cho chỉ định một dịch vụ hoặc thuốc. |
| --- | --- |
| Vai trò | Quản trị |
| Menu | Hệ thống > Danh mục và cấu hình |
| Điều kiện trước | Không có. |

**Các bước thực hiện**

1. Vào **Danh mục và cấu hình**, tìm dịch vụ hoặc thuốc.
2. Bấm **Khóa** để ngừng dùng, **Mở khóa** để dùng lại.

**Kết quả mong đợi:** Mục đang khóa không còn trong danh sách chọn khi chỉ định, kê đơn.

### QT-SIM-6.4. Tra cứu mã ICD-10 và hiệu lực

| Mục đích | Kiểm tra một mã bệnh còn dùng được không. |
| --- | --- |
| Vai trò | Quản trị, Bác sĩ |
| Menu | Hệ thống > Danh mục và cấu hình |
| Điều kiện trước | Không có. |

**Các bước thực hiện**

1. Vào **Danh mục và cấu hình**, chọn tab **ICD-10**.
2. Nhập mã hoặc tên bệnh, bấm **Tìm kiếm**.
3. Xem cột **Hết hiệu lực**.

**Kết quả mong đợi:** Mã có ngày ở cột Hết hiệu lực thì không dùng được từ ngày đó.

### QT-SIM-6.5. Bật hoặc tắt quy tắc kiểm tra

| Mục đích | Điều chỉnh các quy tắc BK, UI, DT, NB. |
| --- | --- |
| Vai trò | Quản trị |
| Menu | Hệ thống > Danh mục và cấu hình |
| Điều kiện trước | Được giao quyền quản trị. |

**Các bước thực hiện**

1. Vào **Danh mục và cấu hình**, chọn tab **Cấu hình quy tắc**.
2. Bấm **Tắt** hoặc **Bật** ở quy tắc cần đổi.

**Kết quả mong đợi:** Cột Tình trạng đổi thành Đang tắt hoặc Đang bật.

**Lưu ý:** Chỉ tắt quy tắc khi thử nghiệm; tắt quy tắc không làm hồ sơ đúng quy định.

### QT-SIM-6.6. Gửi yêu cầu hỗ trợ

| Mục đích | Báo sự cố cho bộ phận CNTT. |
| --- | --- |
| Vai trò | Mọi vai trò |
| Menu | Hệ thống > Gửi yêu cầu hỗ trợ |
| Điều kiện trước | Không có. |

**Các bước thực hiện**

1. Vào **Gửi yêu cầu hỗ trợ**.
2. Chọn **Màn hình** và **Loại yêu cầu**, nhập **Nội dung**.
3. Tick **Tôi đã hỏi trợ lý trước khi gửi** nếu đúng.
4. Bấm **Gửi yêu cầu**.

**Kết quả mong đợi:** Yêu cầu nằm trong bảng Yêu cầu gần đây.

**Lưu ý:** Không ghi họ tên, số thẻ hay mã của người bệnh vào nội dung.

### QT-SIM-6.7. Đổi người dùng

| Mục đích | Chuyển sang vai trò khác khi thử nghiệm. |
| --- | --- |
| Vai trò | Mọi vai trò |
| Menu | Góc trên bên phải mọi màn hình |
| Điều kiện trước | Không có. |

**Các bước thực hiện**

1. Ở ô **Người dùng** góc trên bên phải, chọn người dùng có vai trò cần dùng.

**Kết quả mong đợi:** Tên người dùng mới hiện ở ô Người dùng.

**Lưu ý:** Mini-HIS không có mật khẩu và không chặn màn hình theo vai trò.

## PHẦN 7. Thông báo lỗi và cách xử lý

### QT-SIM-7.1. Lỗi BK-01: chưa có chẩn đoán chính

| Mục đích | Xử lý khi phần mềm báo BK-01. Nguyên nhân: lượt khám chưa có mã ICD-10 nào được đánh dấu là chẩn đoán chính. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã BK-01. |

**Các bước thực hiện**

1. Từ bảng kê, bấm **Mở lượt khám**.
2. Ở khung **Chẩn đoán**, chọn mã bệnh chính ở ô **Mã ICD-10**.
3. Tick **Chẩn đoán chính**, bấm **Thêm chẩn đoán**.
4. Quay lại **Kiểm tra bảng kê**, bấm **Kiểm tra**.

**Kết quả mong đợi:** Không còn lỗi BK-01.

**Lưu ý:** Nếu mã đã có nhưng là Kèm theo, chọn lại đúng mã đó và tick Chẩn đoán chính.

**Căn cứ:** 130/QĐ-BYT (bảng chỉ tiêu có đính chính, sửa đổi) – Bảng 1, MA_BENH_CHINH

### QT-SIM-7.2. Lỗi BK-02: mã ICD-10 không còn hiệu lực

| Mục đích | Xử lý khi phần mềm báo BK-02. Nguyên nhân: mã bệnh đã hết hiệu lực hoặc không có trong danh mục tại ngày khám. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã BK-02. |

**Các bước thực hiện**

1. Từ bảng kê, bấm **Mở lượt khám**.
2. Ở khung **Chẩn đoán**, bấm **Xóa** ở mã bị báo.
3. Chọn mã còn hiệu lực, tick **Chẩn đoán chính** nếu là bệnh chính, bấm **Thêm chẩn đoán**.
4. Kiểm tra lại bảng kê.

**Kết quả mong đợi:** Không còn lỗi BK-02.

**Lưu ý:** Tra hiệu lực của mã ở QT-SIM-6.4.

**Căn cứ:** 130/QĐ-BYT (bảng chỉ tiêu có đính chính, sửa đổi) – Bảng 1, MA_BENH_CHINH

### QT-SIM-7.3. Lỗi BK-03: thẻ BHYT hết hạn nhưng vẫn tính BHYT chi trả

| Mục đích | Xử lý khi phần mềm báo BK-03. Nguyên nhân: ngày khám nằm ngoài Giá trị từ – Giá trị đến của thẻ, trong khi có khoản đánh dấu BHYT chi trả. |
| --- | --- |
| Vai trò | Tiếp đón |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã BK-03. |

**Các bước thực hiện**

1. Hỏi người bệnh đã gia hạn thẻ chưa.
2. Vào **Danh sách tiếp đón**, bấm **Sửa** ở người bệnh.
3. Đã gia hạn: sửa **Giá trị đến** theo thẻ mới. Chưa gia hạn: đổi **Đối tượng** sang Dịch vụ.
4. Bấm **Lưu thay đổi**, sau đó kiểm tra lại bảng kê.

**Kết quả mong đợi:** Không còn lỗi BK-03.

**Lưu ý:** Nếu đã thu tiền theo mức BHYT, thu ngân hủy phiếu thu (QT-SIM-5.4) trước khi đổi đối tượng, rồi thu lại.

**Căn cứ:** 130/QĐ-BYT (bảng chỉ tiêu có đính chính, sửa đổi) – Bảng 1, GT_THE_DEN

### QT-SIM-7.4. Lỗi BK-04: dịch vụ hoặc thuốc ngoài danh mục BHYT đang đánh dấu BHYT chi trả

| Mục đích | Xử lý khi phần mềm báo BK-04. Nguyên nhân: người dùng tick BHYT chi trả cho mục ngoài danh mục. |
| --- | --- |
| Vai trò | Bác sĩ, Thu ngân |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã BK-04. |

**Các bước thực hiện**

1. Nếu dòng đã thu tiền: thu ngân vào **Thu tiền**, bấm **Chọn**, bấm **Hủy phiếu thu**.
2. Bác sĩ mở tab **Chỉ định dịch vụ** hoặc **Đơn thuốc**.
3. Bỏ tick **BHYT chi trả** ở dòng bị báo, bấm **Lưu dòng**.
4. Thu ngân thu lại tiền và kiểm tra lại bảng kê.

**Kết quả mong đợi:** Không còn lỗi BK-04.

**Căn cứ:** 130/QĐ-BYT (bảng chỉ tiêu có đính chính, sửa đổi) – Bảng 3, PHAM_VI

### QT-SIM-7.5. Lỗi BK-05: đơn giá khác khung giá còn hiệu lực

| Mục đích | Xử lý khi phần mềm báo BK-05. Nguyên nhân: giá đã đổi sau khi chỉ định, hoặc dòng dịch vụ còn giữ giá cũ. |
| --- | --- |
| Vai trò | Bác sĩ, Quản trị |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã BK-05. |

**Các bước thực hiện**

1. Từ bảng kê, bấm **Mở lượt khám**, mở tab **Chỉ định dịch vụ**.
2. Bấm **Cập nhật giá** ở dòng bị báo.
3. Kiểm tra lại bảng kê.

**Kết quả mong đợi:** Không còn lỗi BK-05.

**Lưu ý:** Dòng đã thu tiền phải hủy phiếu thu trước.

### QT-SIM-7.6. Lỗi BK-06: đơn mua ngoài nhưng đang tính tiền

| Mục đích | Xử lý khi phần mềm báo BK-06. Nguyên nhân: dòng thuốc thuộc đơn Mua ngoài vẫn tick Tính tiền. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã BK-06. |

**Các bước thực hiện**

1. Từ bảng kê, bấm **Mở lượt khám**, mở tab **Đơn thuốc**.
2. Bỏ tick **Tính tiền** ở dòng thuốc mua ngoài, bấm **Lưu dòng**.
3. Kiểm tra lại bảng kê.

**Kết quả mong đợi:** Không còn lỗi BK-06.

### QT-SIM-7.7. Lỗi BK-07: chưa chọn xử trí

| Mục đích | Xử lý khi phần mềm báo BK-07. Nguyên nhân: bác sĩ chưa chọn Xử trí trước khi kết thúc khám. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Khám lâm sàng |
| Điều kiện trước | Phần mềm đang hiện mã BK-07. |

**Các bước thực hiện**

1. Mở lượt khám, ở khung **Thông tin khám** chọn **Xử trí**.
2. Bấm **Kết thúc khám**.

**Kết quả mong đợi:** Lượt khám chuyển sang Đã kết thúc.

### QT-SIM-7.8. Lỗi UI-01: không sửa, xóa được dòng đã thu tiền

| Mục đích | Xử lý khi phần mềm báo UI-01. Nguyên nhân: dịch vụ hoặc thuốc đã nằm trong một phiếu thu. |
| --- | --- |
| Vai trò | Thu ngân, Bác sĩ |
| Menu | Khám bệnh > Chỉ định dịch vụ; Khám bệnh > Đơn thuốc |
| Điều kiện trước | Phần mềm đang hiện mã UI-01. |

**Các bước thực hiện**

1. Thu ngân vào **Thu tiền**, bấm **Chọn** ở người bệnh.
2. Bấm **Hủy phiếu thu** ở phiếu chứa dòng cần sửa.
3. Bác sĩ sửa hoặc xóa dòng, sau đó thu ngân thu lại tiền.

**Kết quả mong đợi:** Dòng trở về Chưa thu và sửa được.

### QT-SIM-7.9. Lỗi UI-02: bảng kê đã chốt, không sửa được lượt khám

| Mục đích | Xử lý khi phần mềm báo UI-02. Nguyên nhân: lượt khám đã được chốt bảng kê. |
| --- | --- |
| Vai trò | Thu ngân |
| Menu | Viện phí > Kiểm tra bảng kê |
| Điều kiện trước | Phần mềm đang hiện mã UI-02. |

**Các bước thực hiện**

1. Vào **Kiểm tra bảng kê**, bấm **Chọn** ở lượt khám.
2. Bấm **Mở chốt**.
3. Sửa lượt khám, kiểm tra rồi chốt lại.

**Kết quả mong đợi:** Lượt khám sửa được trở lại.

### QT-SIM-7.10. Lỗi DT-01: thiếu liều dùng

| Mục đích | Xử lý khi phần mềm báo DT-01. Nguyên nhân: chưa nhập đủ liều mỗi lần, số lần trong ngày hoặc số ngày. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Phần mềm đang hiện mã DT-01. |

**Các bước thực hiện**

1. Nhập đủ **Liều mỗi lần**, **Số lần/ngày**, **Số ngày**.
2. Bấm **Thêm thuốc**.

**Kết quả mong đợi:** Thuốc được thêm vào đơn.

**Căn cứ:** 26/2025/TT-BYT – Điều 6, Khoản 6

### QT-SIM-7.11. Lỗi DT-02: số ngày dùng thuốc vượt mức tối đa

| Mục đích | Xử lý khi phần mềm báo DT-02. Nguyên nhân: số ngày lớn hơn 30, hoặc lớn hơn 90 với bệnh thuộc Phụ lục VII. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Phần mềm đang hiện mã DT-02. |

**Các bước thực hiện**

1. Nếu bệnh không thuộc danh mục được kê dài ngày: giảm **Số ngày** xuống không quá 30.
2. Nếu bệnh thuộc danh mục: tick **Bệnh thuộc Phụ lục VII**, số ngày tối đa 90.
3. Bấm **Thêm thuốc**.

**Kết quả mong đợi:** Thuốc được thêm vào đơn.

**Căn cứ:** 26/2025/TT-BYT – Điều 6, Khoản 8

### QT-SIM-7.12. Lỗi DT-03: trẻ dưới 72 tháng tuổi chưa có cân nặng

| Mục đích | Xử lý khi phần mềm báo DT-03. Nguyên nhân: chưa nhập cân nặng của trẻ ở Khám lâm sàng. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Đơn thuốc |
| Điều kiện trước | Phần mềm đang hiện mã DT-03. |

**Các bước thực hiện**

1. Mở tab **Khám lâm sàng**, nhập **Cân nặng (kg)**.
2. Bấm **Lưu**.
3. Quay lại tab **Đơn thuốc** và kê thuốc.

**Kết quả mong đợi:** Kê được đơn cho trẻ.

**Căn cứ:** 26/2025/TT-BYT – Điều 6, Khoản 4

### QT-SIM-7.13. Lỗi NB-01: số ngày nghỉ hưởng BHXH vượt quá 30 ngày

| Mục đích | Xử lý khi phần mềm báo NB-01. Nguyên nhân: số ngày nghỉ nhập lớn hơn 30 cho một lần cấp. |
| --- | --- |
| Vai trò | Bác sĩ |
| Menu | Khám bệnh > Chuyển viện, nghỉ hưởng BHXH |
| Điều kiện trước | Phần mềm đang hiện mã NB-01. |

**Các bước thực hiện**

1. Giảm **Số ngày nghỉ** xuống không quá 30.
2. Bấm **Lưu giấy nghỉ**.

**Kết quả mong đợi:** Giấy nghỉ được lưu.

**Lưu ý:** Các trường hợp pháp luật cho phép nghỉ dài hơn chưa được hỗ trợ trong Mini-HIS.

**Căn cứ:** 25/2025/TT-BYT – Phụ lục II, Mẫu số 07
