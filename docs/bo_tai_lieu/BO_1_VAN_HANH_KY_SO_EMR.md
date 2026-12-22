---
title: "Bộ 1. Vận hành ký điện tử và hồ sơ bệnh án điện tử"
---

Tài liệu này cho trợ lý AI đọc để trả lời câu hỏi về ký hồ sơ: ai ký, ký theo thứ tự nào, còn thiếu gì, hủy và sửa ra sao. Nội dung viết lại từ bộ quy trình EMR mẫu (QT.KHTH.13 đến 34, lần ban hành 01.26, chưa ghi ngày ban hành). Chỗ ghi "(chưa chốt)" là chỗ bản mẫu còn để trống; trợ lý không được đoán. Bảng thứ tự ký gốc nằm ở `quy_trinh_ky.csv`.

# 1. Nguyên tắc

### QT-KS-1.1. Phân biệt ảnh chữ ký, ký điện tử và ký số

| Mục đích | Biết loại chữ ký nào có giá trị gì, tránh nhầm ảnh chữ ký với chữ ký số. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Mọi nhân viên có quyền ký |

- **Ảnh chữ ký** là hình chữ ký tay được nạp vào phần mềm. Ảnh chỉ để hiển thị trên phiếu. Riêng tấm ảnh không chứng minh được ai đã ký, ký lúc nào, nội dung có bị sửa sau khi ký hay không.
- **Ký điện tử trong Mini-HIS** là thao tác xác nhận bằng tài khoản và mã PIN của chính người ký. Phần mềm ghi người ký, thời điểm theo giờ máy chủ, mã kiểm tra nội dung phiếu, rồi hiển thị ảnh chữ ký.
- **Ký số** dùng cặp khóa và chứng thư số do tổ chức chứng thực cấp. Sửa nội dung sau khi ký thì phát hiện được.

**Kết quả mong đợi:** Chữ ký trong Mini-HIS là chữ ký mô phỏng, không có giá trị pháp lý. Hồ sơ thật cần chữ ký số hoặc hình thức hợp pháp khác.

Căn cứ: Luật Giao dịch điện tử số 20/2023/QH15 – Điều 3, Điều 22, Điều 23; 13/2025/TT-BYT – Điều 3

### QT-KS-1.2. Nguyên tắc bắt buộc khi ký hồ sơ, không ký thay

| Mục đích | Các điều không được vi phạm khi ký. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Mọi nhân viên có quyền ký |

- Mỗi người ký phần mình làm hoặc mình duyệt, bằng tài khoản và chữ ký của chính mình.
- Không ký thay, không cho mượn tài khoản, mã PIN, thiết bị ký.
- Y lệnh ký trước, thực hiện sau. Ngoại lệ duy nhất là y lệnh miệng khi cấp cứu; bác sĩ nhập và ký bổ sung ngay khi người bệnh ổn định.
- Phiếu chưa ký hoặc thiếu chữ ký được coi là chưa hoàn tất, không được in từ hệ thống.
- Thời điểm ký là giờ máy chủ lúc bấm ký. Ký lại thì lấy thời điểm ký lại, không lùi giờ.

**Nguồn:** QT.KHTH.28 mục 5.1, 6.1; QT.KHTH.15 mục 6.1.2.

### QT-KS-1.3. Ba mức khóa hồ sơ

| Mục đích | Biết vì sao không sửa được phiếu hoặc hồ sơ. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng, Phòng Kế hoạch tổng hợp |

- **Khóa phiếu (cấp 1):** ngay khi ký. Không sửa, không xóa phiếu đã ký khi chưa hủy ký.
- **Khóa bàn giao:** hồ sơ nội trú chuyển Phòng Kế hoạch tổng hợp sau 72 giờ kể từ khi ra viện. Khoa lâm sàng bị hạn chế nhập mới.
- **Khóa lưu trữ (cấp 3):** khi lãnh đạo Phòng Kế hoạch tổng hợp ký duyệt lưu trữ. Hồ sơ chỉ còn đọc.

**Nguồn:** QT.KHTH.28 mục 5.1, 6.5.1.

# 2. Chữ ký của nhân viên

### QT-KS-2.1. Cấp mới hoặc thay đổi chữ ký cho nhân viên

| Mục đích | Nhân viên mới hoặc cần đổi chữ ký được cấp đúng thủ tục. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Nhân viên y tế, Phòng Kế hoạch tổng hợp, Giám đốc, Phòng CNTT |
| Điều kiện trước | Nhân viên có giấy phép hành nghề nếu chức danh yêu cầu. |

**Các bước thực hiện**

1. Nhân viên làm giấy đề nghị (BM.01.QT.KHTH.28), có xác nhận của Trưởng khoa, gửi Phòng Kế hoạch tổng hợp.
2. Phòng Kế hoạch tổng hợp kiểm tra chức danh, giấy phép hành nghề và trình Giám đốc trong (chưa chốt) ngày làm việc.
3. Giám đốc ra quyết định giao chữ ký trong (chưa chốt) ngày làm việc.
4. Phòng CNTT cài đặt, gắn vào tài khoản, bàn giao và hướng dẫn đổi mã PIN trong (chưa chốt) ngày làm việc (BM.02.QT.KHTH.28).

**Kết quả mong đợi:** Nhân viên ký được bằng tài khoản của mình. Thời hạn từng bước (chưa chốt).

**Nguồn:** QT.KHTH.28 mục 6.2, 6.3.

### QT-KS-2.2. Nạp ảnh chữ ký cho nhân viên

| Mục đích | Gắn ảnh chữ ký với đúng một nhân viên để hiển thị khi ký điện tử. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Quản trị |
| Điều kiện trước | Nhân viên có trong danh mục, có quyết định giao chữ ký. Màn hình này thuộc đợt 2, chưa có trong phần mềm. |

**Các bước thực hiện**

1. Mở danh mục nhân viên, chọn nhân viên.
2. Chọn tệp ảnh chữ ký dạng PNG hoặc JPG. Khi nạp nhiều người cùng lúc, đặt tên tệp theo mã nhân viên.
3. Xem trước, đối chiếu họ tên và mã nhân viên, rồi lưu.
4. Nhân viên tự đặt mã PIN ở lần ký đầu tiên. Quản trị không đặt và không biết mã PIN.

**Kết quả mong đợi:** Nhân viên ở trạng thái Sẵn sàng ký khi có đủ ba điều kiện: có ảnh chữ ký, đã đặt mã PIN, tài khoản đang hoạt động.

**Lưu ý:** Ảnh chữ ký trong Mini-HIS là ảnh vẽ giả, không nạp ảnh chữ ký của người thật.

### QT-KS-2.3. Kiểm tra số lượng nhân viên đã có chữ ký

| Mục đích | Biết ai chưa ký được trước khi vận hành. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Quản trị, Phòng Kế hoạch tổng hợp |

**Các bước thực hiện**

1. Lấy danh sách nhân viên đang làm việc có vai trò phải ký theo bảng thứ tự ký.
2. Đếm bốn nhóm: đã sẵn sàng ký, chưa có ảnh chữ ký, chưa đặt mã PIN, tài khoản bị khóa.
3. Kiểm tra trùng: một ảnh gắn cho nhiều người, hoặc một người có nhiều ảnh đang dùng.
4. Với mỗi vai trò phải ký, kiểm tra có ít nhất một người sẵn sàng ký. Vai trò không có ai ký được thì mọi phiếu cần vai trò đó sẽ kẹt.

**Kết quả mong đợi:** Tổng bốn nhóm bằng số nhân viên phải ký; không có ảnh trùng; không vai trò nào trống.

### QT-KS-2.4. Thu hồi chữ ký khi nghỉ việc, chuyển công tác

| Mục đích | Người không còn nhiệm vụ không ký được nữa. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Phòng Tổ chức cán bộ, Phòng CNTT |

**Các bước thực hiện**

1. Phòng Tổ chức cán bộ thông báo nhân sự nghỉ việc hoặc chuyển công tác.
2. Phòng CNTT khóa chữ ký trong (chưa chốt) ngày làm việc kể từ khi nhận thông báo.
3. Kiểm tra các phiếu đang chờ người đó ký và chuyển cho người có thẩm quyền khác.

**Kết quả mong đợi:** Không ký mới được. Các phiếu người đó đã ký trước đây vẫn giữ nguyên giá trị và hiển thị đúng tên.

**Nguồn:** QT.KHTH.28 mục 6.2, 6.3.

### QT-KS-2.5. Mất thiết bị ký, lộ mã PIN hoặc nghi bị ký thay

| Mục đích | Chặn việc người khác dùng chữ ký của mình. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Nhân viên y tế, Phòng CNTT, Phòng Kế hoạch tổng hợp |

**Các bước thực hiện**

1. Báo ngay Phòng CNTT và Phòng Kế hoạch tổng hợp.
2. Phòng CNTT khóa chữ ký ngay khi nhận báo, không chờ văn bản.
3. Phòng CNTT xem nhật ký ký từ thời điểm nghi ngờ, lập danh sách phiếu cần xác minh.
4. Cấp lại chữ ký theo QT-KS-2.1.

**Nguồn:** QT.KHTH.28 mục 6.6.1.

# 3. Thứ tự ký

### QT-KS-3.1. Thứ tự ký hồ sơ ngoại trú

| Mục đích | Biết mỗi phiếu ngoại trú cần mấy chữ ký, của ai, ai ký trước. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, người duyệt kết quả, Trưởng khoa, đại diện đơn vị |

| Phiếu | Khi nào có | Số chữ ký | Thứ tự ký |
|------------------------------------|--------------------------|------------|--------------------------|
| NT-01 Phiếu khám bệnh ngoại trú | Mọi lượt khám | 1 | Bác sĩ |
| NT-02 Phiếu chỉ định cận lâm sàng, thủ thuật | Có chỉ định | 1 | Bác sĩ |
| NT-03 Phiếu kết quả xét nghiệm | Có chỉ định xét nghiệm | 1 | Người duyệt kết quả |
| NT-04 Phiếu kết quả chẩn đoán hình ảnh, thăm dò chức năng | Có chỉ định loại này | 1 | Bác sĩ cận lâm sàng |
| NT-05 Đơn thuốc | Có kê đơn | 1 | Bác sĩ |
| NT-06 Phiếu cập nhật sau ký | Có nội dung phát sinh sau khi đã ký phiếu khám | 1 | Bác sĩ |
| NT-07 Bệnh án ngoại trú (vỏ bệnh án và tổng kết) | Người bệnh có lập bệnh án điều trị ngoại trú | 2 | Bác sĩ, rồi Trưởng/Phó khoa |
| NT-08 Giấy chứng nhận nghỉ việc hưởng BHXH | Có cấp giấy | 2 | Bác sĩ, rồi Đại diện đơn vị |
| NT-09 Giấy chuyển cơ sở khám bệnh, chữa bệnh | Xử trí chuyển viện | 2 | Bác sĩ, rồi Lãnh đạo Bệnh viện |
| NT-10 Giấy hẹn khám lại | Có hẹn khám lại | 2 | Bác sĩ, rồi Giám đốc Bệnh viện |
| NT-11 Phiếu chăm sóc, thực hiện y lệnh ngoại trú | Có chăm sóc hoặc thực hiện y lệnh tại phòng khám | 1 | Điều dưỡng |
| NT-12 Giấy cam đoan thủ thuật | Có thủ thuật cần cam đoan | 1 | Người bệnh |

**Lưu ý:** Chỉ tính những phiếu có phát sinh trong lượt khám. Lượt khám không có xét nghiệm thì không cần phiếu chỉ định và phiếu kết quả.

### QT-KS-3.2. Ký phiếu chỉ định cận lâm sàng

| Mục đích | Phòng xét nghiệm, chẩn đoán hình ảnh chỉ nhận chỉ định đã ký. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ |

**Các bước thực hiện**

1. Bác sĩ kiểm tra đúng người bệnh, đúng dịch vụ, xem hết cảnh báo.
2. Bác sĩ ký ngay khi ra y lệnh, trước khi người bệnh đi làm.
3. Phiếu đã ký tự chuyển sang nơi thực hiện. Chưa ký thì kỹ thuật viên không nhận mẫu.

**Kết quả mong đợi:** Mỗi phiếu chỉ định có một chữ ký của bác sĩ chỉ định.

**Nguồn:** QT.KHTH.15 mục 6.2, 6.3.

### QT-KS-3.3. Ký phiếu kết quả cận lâm sàng

| Mục đích | Kết quả chỉ có hiệu lực khi người được giao quyền đã ký. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Kỹ thuật viên, bác sĩ cận lâm sàng, người duyệt kết quả |

**Các bước thực hiện**

1. Kỹ thuật viên nhập hoặc nhận kết quả, kiểm tra giá trị bất thường.
2. Xét nghiệm: bác sĩ cận lâm sàng hoặc kỹ thuật viên được giao quyền duyệt ký phiếu kết quả.
3. Chẩn đoán hình ảnh, thăm dò chức năng: bác sĩ chuyên khoa ghi mô tả, kết luận rồi ký.
4. Ký xong, kết quả hiện cho bác sĩ điều trị.

**Kết quả mong đợi:** Một chữ ký trên mỗi phiếu kết quả. Phiếu chưa ký không hiển thị bản chính thức.

**Lưu ý:** Mini-HIS yêu cầu người duyệt khác người nhập. Đây là quy ước của Mini-HIS, quy trình của bệnh viện không ghi điều này.

**Nguồn:** QT.KHTH.22 mục 6.1.4, 6.3.

### QT-KS-3.4. Ký đơn thuốc

| Mục đích | Đơn thuốc được phát hành và cấp phát đúng lúc. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, dược |

**Các bước thực hiện**

1. Bác sĩ kiểm tra số định danh người bệnh, liều, số ngày, cảnh báo.
2. Bác sĩ ký đơn khi kết thúc khám.
3. Đơn đã ký chuyển sang trạng thái chờ gửi hệ thống đơn thuốc quốc gia và chờ cấp phát.

**Kết quả mong đợi:** Một chữ ký của người kê đơn. Khoa Dược không cấp phát khi đơn chưa ký.

Căn cứ: 26/2025/TT-BYT – Điều 12

**Nguồn:** QT.KHTH.15 mục 3, 6.2; QT.KHTH.27.

### QT-KS-3.5. Ký kết thúc khám và tổng kết bệnh án ngoại trú

| Mục đích | Đóng lượt khám đúng thứ tự. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, Trưởng khoa, điều dưỡng hành chính |
| Điều kiện trước | Mọi kết quả cận lâm sàng đã được ký. |

**Các bước thực hiện**

1. Bác sĩ ký phiếu khám và đơn thuốc ngay khi kết thúc khám.
2. Người bệnh có lập bệnh án điều trị ngoại trú: bác sĩ ký tổng kết, trình Trưởng khoa ký duyệt trong ngày khám.
3. Điều dưỡng hành chính rà đủ phiếu và chữ ký trong (chưa chốt) ngày làm việc; thiếu thì báo đúng người còn nợ chữ ký.
4. Người được báo bổ sung trong (chưa chốt) ngày làm việc.

**Kết quả mong đợi:** Hồ sơ đủ chữ ký mới bấm hoàn tất được.

**Nguồn:** QT.KHTH.18 mục 6.2; QT.KHTH.25 mục 6.2, 6.3.

### QT-KS-3.6. Ký giấy nghỉ hưởng BHXH và giấy chuyển cơ sở

| Mục đích | Hai loại giấy này cần hai chữ ký theo thứ tự. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, đại diện đơn vị, lãnh đạo |

**Các bước thực hiện**

1. Bác sĩ khám lập giấy, kiểm tra chẩn đoán và số ngày, ký với tư cách người hành nghề.
2. Giấy nghỉ hưởng BHXH: trình người đại diện đơn vị theo bảng phân công (BM.11) ký.
3. Giấy chuyển cơ sở: trình Lãnh đạo hoặc trực lãnh đạo ký ngay khi quyết định chuyển.
4. Chỉ phát hành khi đủ hai chữ ký. Người ký thứ hai vắng thì người được ủy quyền ký, không để bác sĩ ký thay.

**Nguồn:** QT.KHTH.27 mục 6.1.1, 6.1.3 và bảng đặc điểm từng loại giấy.

### QT-KS-3.7. Thứ tự ký hồ sơ nội trú

| Mục đích | Tra cứu người ký các phiếu nội trú. Mini-HIS không có phần nội trú; phần này để trợ lý trả lời cho HIS khác. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng, Trưởng khoa, Lãnh đạo |

| Phiếu | Khi nào có | Số chữ ký | Thứ tự ký |
|------------------------------------|--------------------------|------------|--------------------------|
| NV-01 Tờ điều trị, phiếu y lệnh | Mỗi lần ra y lệnh | 1 | Bác sĩ |
| NV-02 Phiếu chăm sóc, phiếu theo dõi | Mỗi ca | 1 | Điều dưỡng |
| NV-03 Vỏ bệnh án và tổng kết bệnh án | Người bệnh ra viện | 2 | Bác sĩ, rồi Trưởng/Phó khoa |
| NV-04 Giấy ra viện | Người bệnh ra viện | 2 | Bác sĩ, rồi Trưởng/Phó khoa |
| NV-05 Tóm tắt hồ sơ bệnh án | Ra viện hoặc có đề nghị | 2 | Bác sĩ, rồi Giám đốc Bệnh viện |
| NV-06 Biên bản hội chẩn | Có hội chẩn | 2 | Bác sĩ, rồi Giám đốc Bệnh viện |
| NV-07 Phiếu thông qua phẫu thuật | Phẫu thuật có chuẩn bị | 3 | Bác sĩ, rồi Bác sĩ gây mê, rồi Lãnh đạo Bệnh viện |
| NV-08 Phiếu khám tiền mê | Trước phẫu thuật | 1 | Bác sĩ gây mê |
| NV-09 Bảng kiểm chuẩn bị và bàn giao trước phẫu thuật | Trước phẫu thuật | 2 | Điều dưỡng, rồi Điều dưỡng khoa phẫu thuật |
| NV-10 Phiếu tường trình phẫu thuật, thủ thuật | Sau phẫu thuật, thủ thuật | 2 | Bác sĩ, rồi Giám đốc Bệnh viện |
| NV-11 Phiếu gây mê hồi sức | Có gây mê | 1 | Bác sĩ gây mê |
| NV-12 Phiếu bàn giao người bệnh sau phẫu thuật | Chuyển về khoa sau mổ | 2 | Điều dưỡng khoa phẫu thuật, rồi Điều dưỡng |
| NV-13 Phiếu tổng kết giai đoạn điều trị (chuyển khoa) | Chuyển khoa | 2 | Bác sĩ, rồi Bác sĩ khoa đến |
| NV-14 Phiếu bàn giao chuyển khoa, phần bác sĩ | Chuyển khoa | 2 | Bác sĩ, rồi Bác sĩ khoa đến |
| NV-15 Phiếu bàn giao chuyển khoa, phần điều dưỡng | Chuyển khoa | 2 | Điều dưỡng, rồi Điều dưỡng khoa đến |
| NV-16 Giấy chứng nhận thương tích | Có đề nghị | 2 | Bác sĩ, rồi Giám đốc Bệnh viện |

**Nguồn:** QT.KHTH.16, 20, 23, 24, 25, 26, 27, 28.

### QT-KS-3.8. Thứ tự ký biên bản hội chẩn

| Mục đích | Biên bản hội chẩn cần hai chữ ký, Giám đốc ký sau cùng. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thư ký, bác sĩ thực hiện, Giám đốc Bệnh viện |

**Các bước thực hiện**

1. Thư ký nhập ý kiến từng thành viên và kết luận vào biên bản.
2. Bác sĩ thực hiện kiểm tra nội dung rồi ký.
3. Giám đốc Bệnh viện ký sau cùng.

**Kết quả mong đợi:** Biên bản có hai chữ ký trước khi thực hiện y lệnh mới sinh ra từ kết luận.

**Lưu ý:** Cách ký hai chữ ký do dự án chốt. Bản quy trình mẫu yêu cầu từng thành viên ký và chủ tọa ký kết luận.

**Nguồn:** Quyết định của dự án ngày 22/12/2026; QT.KHTH.24 mục 6.1.3, 6.1.4.

### QT-KS-3.9. Thứ tự ký hồ sơ phẫu thuật

| Mục đích | Biết phiếu nào phải đủ chữ ký trước khi đưa người bệnh vào mổ. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, bác sĩ gây mê, phẫu thuật viên, điều dưỡng, Lãnh đạo |

**Các bước thực hiện**

1. Trước mổ: bác sĩ điều trị ký Phiếu thông qua phẫu thuật, bác sĩ gây mê ký Phiếu khám tiền mê và ký xác nhận vào Phiếu thông qua, Lãnh đạo Bệnh viện ký duyệt.
2. Người bệnh hoặc người đại diện ký giấy cam đoan.
3. Điều dưỡng khoa lâm sàng ký bên giao ở Bảng kiểm chuẩn bị; khoa phẫu thuật ký bên nhận.
4. Sau mổ: bác sĩ thực hiện ký Phiếu tường trình, rồi Giám đốc Bệnh viện ký; bác sĩ gây mê ký Phiếu gây mê hồi sức.
5. Chuyển về khoa: điều dưỡng khoa phẫu thuật ký bên giao, điều dưỡng khoa lâm sàng ký bên nhận.

**Lưu ý:** Mổ cấp cứu không dùng Phiếu thông qua phẫu thuật.

**Nguồn:** QT.KHTH.23 lưu đồ trước, trong và sau mổ.

### QT-KS-3.10. Thứ tự ký khi chuyển khoa

| Mục đích | Xác định khoa nào đang chịu trách nhiệm người bệnh. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng của khoa đi và khoa đến |

**Các bước thực hiện**

1. Bác sĩ khoa chuyển đi ký phiếu tổng kết giai đoạn và phiếu bàn giao phần bác sĩ.
2. Điều dưỡng khoa chuyển đi ký phiếu bàn giao phần điều dưỡng.
3. Điều dưỡng khoa đến ký tiếp nhận phần điều dưỡng.
4. Bác sĩ khoa đến ký tiếp nhận phần bác sĩ và phiếu tổng kết giai đoạn.

**Kết quả mong đợi:** Người bệnh vẫn thuộc trách nhiệm khoa chuyển đi cho đến khi khoa đến ký tiếp nhận.

**Nguồn:** QT.KHTH.26 mục 6.1.3 và lưu đồ.

### QT-KS-3.11. Các phiếu cần bác sĩ và Giám đốc cùng ký

| Mục đích | Biết năm loại phiếu có hai chữ ký: bác sĩ thực hiện và Giám đốc Bệnh viện. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, Giám đốc Bệnh viện |

- Giấy hẹn khám lại.
- Tóm tắt hồ sơ bệnh án.
- Biên bản hội chẩn.
- Phiếu tường trình phẫu thuật, thủ thuật.
- Giấy chứng nhận thương tích.

**Các bước thực hiện**

1. Bác sĩ thực hiện lập phiếu, kiểm tra và ký trước.
2. Phiếu tự trình Giám đốc Bệnh viện ký sau.
3. Chỉ phát hành khi đủ hai chữ ký.

**Lưu ý:** Chỉ ký phiếu in và biểu mẫu. Dữ liệu XML không ký số.

**Nguồn:** Quyết định của dự án ngày 22/12/2026.

# 4. Tổng hợp hồ sơ

### QT-KS-4.1. Đếm phiếu và chữ ký của một hồ sơ

| Mục đích | Trả lời hồ sơ cần bao nhiêu chữ ký, đã có bao nhiêu, còn thiếu bao nhiêu. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng hành chính, Phòng Kế hoạch tổng hợp |

**Các bước thực hiện**

1. Liệt kê các phiếu thực sự phát sinh trong lượt khám.
2. Tra bảng thứ tự ký, lấy số chữ ký cần của từng phiếu.
3. Đếm chữ ký hợp lệ: đúng vai trò, đúng thứ tự, chưa bị hủy.
4. Phân loại phiếu: Đã ký đủ, Ký một phần, Chưa ký.
5. Số chữ ký còn thiếu bằng tổng cần trừ tổng hợp lệ.

**Kết quả mong đợi:** Bảng tổng hợp có số phiếu đã ký đủ, số phiếu chưa ký đủ, số chữ ký đã có trên tổng số cần.

**Ví dụ:** Lượt khám có một xét nghiệm, một đơn thuốc, một giấy nghỉ hưởng BHXH. Có 5 phiếu: phiếu khám, phiếu chỉ định, phiếu kết quả, đơn thuốc, giấy nghỉ. Số chữ ký cần là 1 + 1 + 1 + 1 + 2 = 6.

### QT-KS-4.2. Hồ sơ còn thiếu chữ ký: ai trình ký, ai là người ký tiếp theo

| Mục đích | Biết phiếu đang kẹt ở ai. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng hành chính, Phòng Kế hoạch tổng hợp |

- **Người trình ký** là người vừa ký bước trước và bấm trình lên bước sau. Phiếu chưa có chữ ký nào thì người trình ký là người lập phiếu.
- **Người ký tiếp theo** là bước có số thứ tự nhỏ nhất chưa có chữ ký hợp lệ. Bước sau không ký được khi bước trước chưa ký.
- Bước tiếp theo gắn với một vai trò thì mọi người sẵn sàng ký có vai trò đó đều ký được, trừ khi người trình đã chỉ định đích danh.
- Phiếu bị từ chối quay về người lập, kèm lý do.

**Kết quả mong đợi:** Mỗi phiếu chưa đủ chữ ký luôn chỉ ra được: ai trình, trình lúc nào, ai ký tiếp, đã chờ bao lâu.

### QT-KS-4.3. Kiểm tra hồ sơ đủ điều kiện hoàn tất

| Mục đích | Biết vì sao nút hoàn tất hồ sơ bị chặn. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng hành chính |

**Các bước thực hiện**

1. Kiểm tra đủ phiếu: phiếu khám, kết quả của mọi chỉ định, đơn thuốc, giấy tờ đã cấp.
2. Kiểm tra mọi phiếu đã đủ chữ ký theo QT-KS-4.1.
3. Kiểm tra chẩn đoán chính có mã ICD-10 và có hướng xử trí.
4. Kiểm tra bản giấy phát sinh đã được quét vào hồ sơ.
5. Còn thiếu thì báo đúng người theo QT-KS-4.2.

**Kết quả mong đợi:** Hồ sơ hoàn tất. Chỉ hồ sơ đã hoàn tất, đủ chữ ký mới được tạo và gửi dữ liệu XML BHYT.

**Nguồn:** QT.KHTH.25 mục 6.1.3, 6.3, 6.4.5.

### QT-KS-4.4. Các trạng thái của hồ sơ

| Mục đích | Hiểu hồ sơ đang ở đâu. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, Phòng Kế hoạch tổng hợp |

- Hồ sơ nội trú: Đang điều trị, Chờ bàn giao, Chờ tiếp nhận, Đã tiếp nhận, Trả về khoa, Chờ phê duyệt, Lưu trữ dài hạn (chỉ đọc).
- Hồ sơ trong Mini-HIS: Đang khám, Chờ đủ chữ ký, Hoàn tất, Đã khóa, Đang mở để sửa.

**Lưu ý:** Trạng thái của Mini-HIS được rút gọn cho phòng khám, không dùng để thay trạng thái nội trú.

**Nguồn:** QT.KHTH.29 mục 6.2.

### QT-KS-4.5. Thời hạn ký và bàn giao

| Mục đích | Biết hồ sơ có quá hạn hay chưa. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, Trưởng khoa, Phòng Kế hoạch tổng hợp |

- Phiếu khám ngoại trú, đơn thuốc: ký ngay khi kết thúc khám.
- Trưởng khoa ký duyệt bệnh án ngoại trú: trong ngày khám; chậm nhất (chưa chốt) giờ.
- Phiếu chăm sóc: ký trước khi hết ca.
- Khoa hoàn thiện hồ sơ nội trú: 24 giờ kể từ khi ra viện. Bàn giao: không quá 72 giờ.
- Người ký giấy tờ cho người bệnh: ưu tiên ký trong 30 phút.

**Nguồn:** QT.KHTH.25 mục 6.2; QT.KHTH.27 mục 6.1.3; QT.KHTH.29 mục 6.3.

# 5. Hủy ký, đính chính

### QT-KS-5.1. Hủy ký khi nội dung chưa được thực hiện

| Mục đích | Sửa phiếu ký nhầm khi chưa ai làm theo phiếu đó. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng, kỹ thuật viên |
| Điều kiện trước | Thuốc chưa phát, cận lâm sàng chưa làm, thủ thuật chưa thực hiện. |

**Các bước thực hiện**

1. Người đã ký đăng nhập bằng tài khoản của mình, chọn phiếu, chọn hủy ký, ghi lý do.
2. Sửa nội dung.
3. Ký lại. Phiếu có nhiều bước ký thì các bước sau phải ký lại từ đầu.

**Kết quả mong đợi:** Nhật ký còn cả chữ ký cũ, lý do hủy và chữ ký mới. Phiếu cũ không bị xóa.

**Nguồn:** QT.KHTH.28 mục 6.5.2.

### QT-KS-5.2. Phiếu đã thực hiện (thuốc đã phát, xét nghiệm đã làm) thì không hủy ký được

| Mục đích | Xử lý khi phần mềm từ chối hủy ký. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, điều dưỡng |

**Nguyên nhân:** Thuốc đã phát, xét nghiệm đã xong, thủ thuật hoặc hội chẩn đã thực hiện thì không được hủy ký hay xóa.

**Cách xử lý**

1. Xử trí an toàn cho người bệnh trước, báo bác sĩ chỉ định và Trưởng khoa.
2. Nội dung bổ sung: lập phiếu cập nhật hoặc y lệnh mới, ký riêng.
3. Nội dung sai cần sửa: đề nghị đính chính theo QT-KS-5.3.

**Nguồn:** QT.KHTH.28 mục 6.1.3, 6.5.2; QT.KHTH.34 mục 6.1.2.

### QT-KS-5.3. Đính chính khi dữ liệu chưa gửi cổng giám định

| Mục đích | Sửa hồ sơ đã ký có phê duyệt và lưu vết. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, Trưởng khoa, Phòng Kế hoạch tổng hợp, Phòng CNTT |

**Các bước thực hiện**

1. Người đề nghị nêu phiếu cần sửa, nội dung hiện tại, nội dung đề nghị, lý do.
2. Trưởng khoa duyệt trong 04 giờ làm việc.
3. Hồ sơ đã ra viện: Phòng Kế hoạch tổng hợp thẩm định trong 01 ngày làm việc; bệnh án tử vong hoặc liên quan bảo mật thì trình Giám đốc.
4. Phòng CNTT mở khóa đúng phiếu, đúng người, có thời hạn.
5. Người được duyệt sửa đúng nội dung đã duyệt rồi ký lại.
6. Phòng CNTT thu hồi quyền mở khóa.

**Kết quả mong đợi:** Bản gốc giữ nguyên là phiên bản 1.0, bản sửa là 1.1. Thời điểm ký lại là thời điểm thật.

**Nguồn:** QT.KHTH.34 mục 6.1.7, 6.1.8, 6.2.

### QT-KS-5.4. Đính chính khi dữ liệu XML đã gửi cổng giám định

| Mục đích | Hồ sơ và dữ liệu trên cổng luôn khớp nhau. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Phòng Tài chính kế toán, Phòng Kế hoạch tổng hợp, Phòng CNTT, bác sĩ |

**Các bước thực hiện**

1. Bác sĩ lập đơn, Trưởng khoa xác nhận.
2. Bộ phận BHYT xem trạng thái trên cổng.
3. Trường hợp A, cơ quan BHXH chưa duyệt giám định: thu hồi dữ liệu sai trên cổng, mở khóa, sửa, ký lại, xuất XML mới và gửi lại.
4. Trường hợp B, cơ quan BHXH đã duyệt: gửi công văn giải trình do Giám đốc ký; chỉ sửa khi hồ sơ đã được trả về.
5. Thu hồi quyền mở khóa, khóa lại hồ sơ.

**Lưu ý:** Không sửa hồ sơ khi chưa xử lý xong dữ liệu đã gửi. Không xóa hay thay đổi thuốc, vật tư, thủ thuật đã thực hiện.

**Nguồn:** QT.KHTH.34 mục 6.1.5, 6.3.

### QT-KS-5.5. Đính chính hồ sơ đã lưu trữ

| Mục đích | Mở hồ sơ ở trạng thái chỉ đọc đúng thẩm quyền. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Phòng Kế hoạch tổng hợp, Giám đốc, Phòng CNTT |

**Các bước thực hiện**

1. Tiếp nhận đơn kèm giấy tờ xác minh và tài liệu chứng minh.
2. Phòng Kế hoạch tổng hợp thẩm định, lấy ý kiến khoa điều trị.
3. Giám đốc hoặc người được ủy quyền ký duyệt, ghi rõ phạm vi được sửa.
4. Mở đúng hồ sơ, sửa đúng nội dung, ký lại, rồi trả về trạng thái chỉ đọc.

**Lưu ý:** Hồ sơ đang bị kiểm tra, điều tra, khiếu nại thì không sửa khi chưa có chỉ đạo của Giám đốc.

**Nguồn:** QT.KHTH.34 mục 6.4.

# 6. Lỗi và sự cố khi ký

### QT-KS-6.1. Không ký được phiếu

| Mục đích | Tìm nguyên nhân khi không ký được. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, kỹ thuật viên, điều dưỡng, Phòng CNTT |

**Cách xử lý:** kiểm tra lần lượt

1. Tài khoản có đúng vai trò của bước ký không.
2. Bước ký trước đã xong chưa; xem người ký tiếp theo ở QT-KS-4.2.
3. Đã có ảnh chữ ký và đã đặt mã PIN chưa; với chữ ký số thật thì xem thiết bị và chứng thư số còn hạn không.
4. Phiếu có thiếu mục bắt buộc không.
5. Hồ sơ có đang bị khóa bàn giao hoặc khóa lưu trữ không.

**Lưu ý:** Không nhờ người khác ký thay trong lúc chờ. Báo Phòng CNTT.

**Nguồn:** QT.KHTH.22 mục 6.4.3; QT.KHTH.28 mục 6.1.

### QT-KS-6.2. Hệ thống ngừng khi đang ký

| Mục đích | Không mất hồ sơ khi phần mềm gián đoạn. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Mọi nhân viên có quyền ký |

**Cách xử lý**

1. Ghi và ký tay trên biểu mẫu giấy dự phòng.
2. Khi hệ thống chạy lại, nhập bổ sung và ký điện tử; thời điểm ký là lúc ký thật.
3. Quét bản giấy vào đúng hồ sơ.

**Nguồn:** QT.KHTH.33; QT.KHTH.25 mục 6.5.1.

### QT-KS-6.3. Kết quả đã ký gắn sai người bệnh

| Mục đích | Thu hồi kết quả sai trước khi bác sĩ dùng. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Kỹ thuật viên, bác sĩ cận lâm sàng, bác sĩ |

**Cách xử lý**

1. Báo ngay Trưởng khoa cận lâm sàng và bác sĩ điều trị.
2. Thu hồi phiếu sai, giữ bản cũ trong lịch sử.
3. Phát hành phiếu mới đúng người bệnh, có chữ ký mới.

**Nguồn:** QT.KHTH.22 mục 6.4.2, 6.4.4.
