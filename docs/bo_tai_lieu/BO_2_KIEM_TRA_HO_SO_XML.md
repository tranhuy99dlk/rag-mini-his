---
title: "Bộ 2. Kiểm tra hồ sơ và dữ liệu XML theo quy định Bộ Y tế và giám định BHYT"
---

Tài liệu này cho trợ lý AI đọc để trả lời câu hỏi về kiểm tra hồ sơ trước khi gửi giám định BHYT. Danh mục trường nằm ở `truong_xml.csv`, chỉ gồm Bảng 1 đến Bảng 4.

**Mức tin cậy.** Danh mục trường do AI trích từ bản đăng trên trang tra cứu văn bản, chưa đối chiếu với bản ký số của Quyết định 3556/QĐ-BYT. Trước khi dùng cho hồ sơ thật phải đối chiếu bản gốc.

# 1. Chuẩn dữ liệu đang áp dụng

### QT-KT-1.1. Chuẩn XML đang áp dụng

| Mục đích | Biết dùng văn bản nào khi kiểm tra dữ liệu. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT, IT |

- Văn bản nền là Quyết định 130/QĐ-BYT ngày 18/01/2023.
- Các lần sửa đổi: 4750/QĐ-BYT ngày 29/12/2023; 3176/QĐ-BYT ngày 29/10/2024; 1931/QĐ-BYT ngày 29/06/2026; 3556/QĐ-BYT ngày 18/11/2026.
- Quyết định 3556/QĐ-BYT có hiệu lực từ ngày ký. Nội dung không nêu trong đó thì giữ theo các quyết định trước.
- Bộ dữ liệu gồm bảng trạng thái khám bệnh, chữa bệnh gửi lúc tiếp nhận và 15 bảng dữ liệu. Phòng khám ngoại trú thường dùng Bảng 1 tổng hợp, Bảng 2 thuốc, Bảng 3 dịch vụ và vật tư, Bảng 4 cận lâm sàng; thêm bảng giấy tờ khi có cấp giấy.

**Lưu ý:** Phải đọc các quyết định theo chuỗi. Chỉ đọc bản mới nhất sẽ thiếu những trường không bị sửa.

Căn cứ: 3556/QĐ-BYT – Điều 1, Điều 3

### QT-KT-1.2. Trường XML đã đổi so với bảng cũ

| Mục đích | Tránh kiểm tra theo độ dài, kiểu dữ liệu đã lỗi thời. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

Bảng chỉ tiêu cũ trong kho tri thức dừng ở mức sửa đổi của Quyết định 4750. So với bảng đó, các trường sau đã khác:

| Trường | Bảng đang có trong kho | Theo QĐ 3556 |
|---|---|---|
| SO_CCCD (Bảng 1) | kiểu Số; độ dài 15 | kiểu Chuỗi; không giới hạn độ dài |
| MA_QUOCTICH (Bảng 1) | kiểu Số | kiểu Chuỗi |
| MA_DANTOC (Bảng 1) | kiểu Số | kiểu Chuỗi |
| MA_NGHE_NGHIEP (Bảng 1) | kiểu Số; độ dài 5 | kiểu Chuỗi; độ dài 2 |
| DIEN_THOAI (Bảng 1) | kiểu Số | kiểu Chuỗi |
| MA_BENH_KHAC (Bảng 1) | Chưa có trường này | Trường mới, chỉ tiêu 29 |
| MA_BENH_YHCT (Bảng 1) | độ dài 255 | độ dài 150 |
| MA_DOITUONG_KCB (Bảng 1) | độ dài 3 | độ dài 50 |
| T_BNCCT_LK (Bảng 1) | Chưa có trường này | Trường mới, chỉ tiêu 51 |
| MA_LOAI_KCB (Bảng 1) | kiểu Số; độ dài 2 | kiểu Chuỗi; độ dài 10 |
| MA_TTDV (Bảng 1) | độ dài 10 | độ dài 255 |
| MUC_HUONG (Bảng 2) | độ dài 3 | độ dài 4 |
| MA_KHOA (Bảng 2) | độ dài 15 | độ dài 50 |
| TT_THAU (Bảng 3) | độ dài 25 | độ dài 50 |
| MUC_HUONG (Bảng 3) | độ dài 3 | độ dài 4 |
| MA_KHOA (Bảng 3) | độ dài 20 | độ dài 50 |
| MA_BENH_YHCT (Bảng 3) | độ dài 255 | độ dài 150 |
| MA_DICH_VU (Bảng 4) | độ dài 15 | độ dài 50 |
| MA_CHI_SO (Bảng 4) | độ dài 50 | độ dài 255 |
| GIA_TRI (Bảng 4) | độ dài 50 | độ dài 255 |

**Lưu ý:** Bảng 1 thêm hai trường nên số thứ tự chỉ tiêu bị đẩy. Ví dụ DIA_CHI từ 11 thành 12. Khi tra cứu nên dùng tên trường, không dùng số thứ tự. Bảng so sánh không cho biết thay đổi đến từ quyết định 3176, 1931 hay 3556.

### QT-KT-1.3. Điều kiện trước khi tạo XML

| Mục đích | Không gửi dữ liệu của hồ sơ chưa xong. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Các bước thực hiện**

1. Hồ sơ đã hoàn tất và đủ chữ ký theo QT-KS-4.3. Thiếu thì báo lỗi XM-07.
2. Bảng kê đã chốt. Chưa chốt thì báo lỗi XM-01.
3. Đối tượng là BHYT và thẻ có giá trị tại ngày khám.
4. Chạy kiểm tra năm lớp theo QT-KT-2.1.

**Nguồn:** QT.KHTH.25 mục 6.4.5: chỉ đẩy XML lên cổng sau khi hồ sơ hoàn tất, đủ chữ ký.

# 2. Các bước kiểm tra hồ sơ

### QT-KT-2.1. Thứ tự kiểm tra năm lớp

| Mục đích | Tìm lỗi từ gốc, tránh sửa tiền khi lỗi nằm ở hành chính. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, thu ngân |

1. **Lớp 1, đủ phiếu và chữ ký:** mọi phiếu phát sinh đã ký đủ (QT-KS-4.1).
2. **Lớp 2, hành chính và thẻ:** định danh, ngày sinh, thẻ BHYT (QT-KT-2.2, QT-KT-2.3).
3. **Lớp 3, thời gian:** thứ tự vào, y lệnh, thực hiện, kết quả, ra (QT-KT-2.4).
4. **Lớp 4, chuyên môn:** mã bệnh, người hành nghề, kết quả cận lâm sàng (QT-KT-2.5, QT-KT-2.6, QT-KT-2.8).
5. **Lớp 5, tiền:** từng dòng rồi đến tổng (QT-KT-2.7).

**Kết quả mong đợi:** Mỗi lỗi nêu tên bảng, tên trường, giá trị sai, cách sửa và căn cứ.

**Lưu ý:** Thứ tự năm lớp là đề xuất của dự án, không phải quy định của Bộ Y tế.

### QT-KT-2.2. Kiểm tra thông tin hành chính

| Mục đích | Phát hiện thiếu định danh, sai định dạng ngày sinh. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Tiếp đón, bộ phận BHYT |

- SO_CCCD có giá trị. Chỉ để trống khi bất khả kháng; nên ghi lý do vào hồ sơ (đề xuất của dự án).
- SO_CCCD lưu dạng chuỗi, giữ số 0 ở đầu.
- HO_TEN, NGAY_SINH, GIOI_TINH có giá trị. NGAY_SINH đủ 12 ký tự.
- Trẻ chưa có giấy khai sinh ghi họ tên theo mẹ, cha hoặc người giám hộ.
- MATINH_CU_TRU, MAXA_CU_TRU dùng danh mục hành chính mới; MAHUYEN_CU_TRU được để trống.

**Cách xử lý:** Sửa ở màn hình đăng ký khi bảng kê chưa chốt.

Căn cứ: 3556/QĐ-BYT – Bảng 1, SO_CCCD, NGAY_SINH, MATINH_CU_TRU

### QT-KT-2.3. Kiểm tra thẻ BHYT

| Mục đích | Thẻ đúng và còn giá trị trong thời gian khám. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Tiếp đón, bộ phận BHYT |

- MA_THE_BHYT, MA_DKBD, GT_THE_TU, GT_THE_DEN có cùng số phần tử khi người bệnh dùng nhiều thẻ; các phần cách nhau bằng dấu chấm phẩy và cùng thứ tự.
- Ngày khám nằm trong khoảng GT_THE_TU đến GT_THE_DEN.
- Lượt khám không thuộc BHYT thì để trống các trường thẻ.
- T_BNCCT_LK và NGAY_MIEN_CCT lấy từ tra cứu trên Cổng BHXH, không tự tính.

**Lưu ý:** Mini-HIS không kết nối Cổng BHXH, nên hai trường tra cứu để giá trị mô phỏng.

Căn cứ: 3556/QĐ-BYT – Bảng 1, MA_THE_BHYT, GT_THE_TU, GT_THE_DEN, T_BNCCT_LK

### QT-KT-2.4. Kiểm tra thời gian

| Mục đích | Phát hiện y lệnh trước khi vào, kết quả trước khi làm. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, bác sĩ |

- Mọi trường thời điểm có dạng yyyymmddHHMM, đủ 12 ký tự.
- NGAY_VAO không sau NGAY_YL.
- NGAY_YL không sau NGAY_TH_YL.
- NGAY_TH_YL không sau NGAY_KQ.
- NGAY_YL không sau NGAY_RA; NGAY_VAO không sau NGAY_RA.
- NGAY_KQ được phép sau NGAY_RA khi kết quả trả sau khi kết thúc khám; khi đó bổ sung dữ liệu sau trong thời hạn quy định.
- SO_NGAY_DTRI bằng NGAY_RA trừ NGAY_VAO cộng 1.

**Lưu ý:** Quan hệ trước sau giữa các mốc là quy tắc logic do dự án đặt. Bản trích QĐ 3556 ghi thời hạn bổ sung kết quả là 60 ngày, trước đây là 30 ngày; con số này cần xác nhận với bản gốc.

Căn cứ: 3556/QĐ-BYT – Bảng 3, NGAY_YL, NGAY_TH_YL, NGAY_KQ

### QT-KT-2.5. Kiểm tra mã bệnh

| Mục đích | Đúng một bệnh chính, không ghi nghi ngờ vào bệnh kèm. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bác sĩ, bộ phận BHYT |

- MA_BENH_CHINH có đúng một mã ICD-10.
- MA_BENH_KT có tối đa 12 mã, cách nhau bằng dấu chấm phẩy, không trùng bệnh chính.
- Chẩn đoán nghi ngờ hoặc theo dõi đã loại trừ thì ghi vào MA_BENH_KHAC, không ghi vào MA_BENH_KT.
- MA_BENH ở Bảng 3 là mã bệnh làm lý do chỉ định dịch vụ, nên phải có trong chẩn đoán của lượt khám.

**Cách xử lý:** Bác sĩ sửa chẩn đoán. Phiếu khám đã ký thì theo QT-KS-5.1 hoặc QT-KS-5.3.

Căn cứ: 3556/QĐ-BYT – Bảng 1, MA_BENH_CHINH, MA_BENH_KT, MA_BENH_KHAC

### QT-KT-2.6. Kiểm tra người hành nghề

| Mục đích | Người ký trên hồ sơ và người trong XML là một. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, quản trị |

- MA_BAC_SI ghi số giấy phép hành nghề của người chỉ định.
- NGUOI_THUC_HIEN ghi số giấy phép hành nghề của người thực hiện; người không có giấy phép thì ghi số định danh.
- MA_BS_DOC_KQ là người đọc, duyệt kết quả, trùng với người ký phiếu kết quả.
- MA_TTDV là người đứng đầu cơ sở hoặc người được ủy quyền.
- Người ký phiếu trên phần mềm và mã trong XML phải là cùng một người.

**Cách xử lý:** Thiếu số giấy phép thì bổ sung trong danh mục nhân viên. Người ký khác người trong XML thì phải tìm nguyên nhân, không sửa XML cho khớp.

**Lưu ý:** Đối chiếu người ký với XML là quy tắc của dự án.

Căn cứ: 3556/QĐ-BYT – Bảng 3, MA_BAC_SI, NGUOI_THUC_HIEN

### QT-KT-2.7. Kiểm tra tiền

| Mục đích | Tổng ở Bảng 1 khớp chi tiết ở Bảng 2, Bảng 3. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Từng dòng**

- Bảng 2: THANH_TIEN_BV bằng SO_LUONG nhân DON_GIA; THANH_TIEN_BH nhân thêm TYLE_TT_BH chia 100.
- Bảng 3: THANH_TIEN_BV bằng SO_LUONG nhân DON_GIA_BV nhân TYLE_TT_DV chia 100; THANH_TIEN_BH dùng DON_GIA_BH và nhân thêm TYLE_TT_BH chia 100.
- T_BNTT bằng THANH_TIEN_BV trừ T_BHTT trừ T_BNCCT.
- Dòng PHAM_VI bằng 2 thì TYLE_TT_BH bằng 0.
- Tiền làm tròn 2 chữ số thập phân; số lượng, đơn giá làm tròn 3 chữ số.

**Tổng ở Bảng 1**

- T_TONGCHI_BV, T_TONGCHI_BH, T_BNTT bằng tổng cột tương ứng của Bảng 2 và Bảng 3.
- T_BNCCT và T_BHTT cũng cộng từ hai bảng, sau đó điều chỉnh khi người bệnh đã cùng chi trả vượt 6 tháng lương cơ sở và đủ 5 năm liên tục.

**Lưu ý:** Công thức T_BNCCT ở Bảng 2 có thêm hệ số mức hưởng, cách diễn đạt khác Bảng 3; cần xác nhận với bản gốc trước khi viết mã nguồn.

Căn cứ: 3556/QĐ-BYT – Bảng 1, T_TONGCHI_BV, T_TONGCHI_BH, T_BNTT, T_BNCCT, T_BHTT

### QT-KT-2.8. Kiểm tra kết quả cận lâm sàng

| Mục đích | Dịch vụ cận lâm sàng ở Bảng 3 phải có kết quả ở Bảng 4. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Kỹ thuật viên, bộ phận BHYT |

- Mỗi dịch vụ cận lâm sàng ở Bảng 3 có ít nhất một dòng ở Bảng 4 cùng MA_DICH_VU.
- Xét nghiệm có GIA_TRI; chỉ số có đơn vị thì có DON_VI_DO.
- Chẩn đoán hình ảnh, thăm dò chức năng có MO_TA hoặc KET_LUAN.
- KET_LUAN để trống khi kết quả đã nằm ở GIA_TRI.
- NGAY_KQ ở Bảng 4 trùng với Bảng 3.
- Phiếu kết quả đã được ký. Chưa ký thì không xuất.

Căn cứ: 3556/QĐ-BYT – Bảng 4, MA_DICH_VU, GIA_TRI, KET_LUAN, NGAY_KQ

### QT-KT-2.9. Khám ngoại trú rồi vào nội trú

| Mục đích | Lập XML đúng khi người bệnh làm cận lâm sàng ngoại trú rồi nhập viện. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT |

- Quyết định 3556/QĐ-BYT có điều riêng cho trường hợp này: cơ sở xác định MUC_HUONG cho từng dịch vụ ở Bảng 2 và Bảng 3.
- Kết quả cận lâm sàng đã làm lúc ngoại trú có thể được dùng lại cho đợt nội trú.

**Lưu ý:** Cách ghi cụ thể cần xác nhận với bản gốc Điều 2. Mini-HIS không có nội trú nên không kiểm tra trường hợp này.

Căn cứ: 3556/QĐ-BYT – Điều 2

# 3. Danh mục trường dữ liệu

### QT-KT-3.1. Bảng 1, thông tin người bệnh

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_LK | 1 | Chuỗi, 100 | Bắt buộc, duy nhất, trùng ở mọi bảng của một lượt |
| STT | 2 | Số, 10 | Tăng dần từ 1 |
| MA_BN | 3 | Chuỗi, 100 | Mã người bệnh của cơ sở |
| HO_TEN | 4 | Chuỗi, 255 | Bắt buộc |
| SO_CCCD | 5 | Chuỗi, không giới hạn | Số định danh, căn cước; người nước ngoài ghi hộ chiếu; chỉ để trống khi bất khả kháng |
| NGAY_SINH | 6 | Chuỗi, 12 | yyyymmddHHMM; không rõ giờ phút hoặc ngày tháng thì ghi 0000 ở phần đó |
| GIOI_TINH | 7 | Số, 1 | 1 nam, 2 nữ, 3 chưa xác định |
| NHOM_MAU | 8 | Chuỗi, 5 | Không có thì để trống |
| MA_QUOCTICH | 9 | Chuỗi, 3 | Theo danh mục quốc tịch |
| MA_DANTOC | 10 | Chuỗi, 2 | Theo danh mục dân tộc |
| MA_NGHE_NGHIEP | 11 | Chuỗi, 2 | Mã nghề cấp 2; không có nghề ghi 00 |
| DIA_CHI | 12 | Chuỗi, 1024 | Nơi cư trú hiện tại |
| MATINH_CU_TRU | 13 | Chuỗi, 3 | Danh mục hành chính mới (QĐ 19/2025/QĐ-TTg) |
| MAHUYEN_CU_TRU | 14 | Chuỗi, 3 | Được để trống |
| MAXA_CU_TRU | 15 | Chuỗi, 5 | Danh mục hành chính mới; xã chưa có mã thì để trống |
| DIEN_THOAI | 16 | Chuỗi, 15 | Có thì ghi |

### QT-KT-3.2. Bảng 1, thẻ BHYT, lý do và chẩn đoán

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_THE_BHYT | 17 | Chuỗi, không giới hạn | Nhiều thẻ cách nhau bằng dấu chấm phẩy; không BHYT thì để trống |
| MA_DKBD | 18 | Chuỗi, không giới hạn | 5 ký tự mỗi mã, cùng số lượng và thứ tự với MA_THE_BHYT |
| GT_THE_TU | 19 | Chuỗi, không giới hạn | yyyymmdd, theo từng thẻ |
| GT_THE_DEN | 20 | Chuỗi, không giới hạn | yyyymmdd, theo từng thẻ |
| NGAY_MIEN_CCT | 21 | Chuỗi, 12 | Theo tra cứu trên Cổng BHXH; không có thì để trống |
| LY_DO_VV | 22 | Chuỗi, không giới hạn | Lý do đến khám |
| LY_DO_VNT | 23 | Chuỗi, không giới hạn | Chỉ khi vào nội trú hoặc điều trị ban ngày |
| MA_LY_DO_VNT | 24 | Chuỗi, 5 | Chờ danh mục của Bộ Y tế |
| CHAN_DOAN_VAO | 25 | Chuỗi, không giới hạn | Chẩn đoán lúc tiếp nhận |
| CHAN_DOAN_RV | 26 | Chuỗi, không giới hạn | Chẩn đoán khi kết thúc |
| MA_BENH_CHINH | 27 | Chuỗi, 7 | Bắt buộc, đúng một mã ICD-10 |
| MA_BENH_KT | 28 | Chuỗi, 100 | Tối đa 12 mã, cách nhau bằng dấu chấm phẩy; không ghi chẩn đoán nghi ngờ |
| MA_BENH_KHAC | 29 | Chuỗi, không giới hạn | Mã của chẩn đoán nghi ngờ hoặc theo dõi đã loại trừ; không có thì để trống |
| MA_BENH_YHCT | 30 | Chuỗi, 150 | Tối đa 13 mã, bệnh chính đứng trước |
| MA_PTTT_QT | 31 | Chuỗi, 125 | Chỉ khi có phẫu thuật, thủ thuật |
| MA_DOITUONG_KCB | 32 | Chuỗi, 50 | Theo danh mục dùng chung; nhiều mã cách nhau bằng dấu chấm phẩy |
| MA_NOI_DI | 33 | Chuỗi, 5 | Chỉ khi được chuyển đến |
| MA_NOI_DEN | 34 | Chuỗi, 5 | Bắt buộc khi xử trí chuyển cơ sở |
| MA_TAI_NAN | 35 | Số, 1 | Theo danh mục tai nạn thương tích |

### QT-KT-3.3. Bảng 1, thời gian và kết quả điều trị

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| NGAY_VAO | 36 | Chuỗi, 12 | Bắt buộc, yyyymmddHHMM |
| NGAY_VAO_NOI_TRU | 37 | Chuỗi, 12 | Chỉ khi vào nội trú hoặc điều trị ban ngày |
| NGAY_RA | 38 | Chuỗi, 12 | Bắt buộc, yyyymmddHHMM, không trước NGAY_VAO |
| GIAY_CHUYEN_TUYEN | 39 | Chuỗi, 50 | Số giấy chuyển hoặc giấy hẹn khám lại |
| SO_NGAY_DTRI | 40 | Số, 3 | NGAY_RA trừ NGAY_VAO cộng 1 |
| PP_DIEU_TRI | 41 | Chuỗi, không giới hạn | Phương pháp điều trị |
| KET_QUA_DTRI | 42 | Số, 1 | Mã 1 đến 8 |
| MA_LOAI_RV | 43 | Số, 1 | Mã 1 đến 5 |
| GHI_CHU | 44 | Chuỗi, không giới hạn | Lời dặn |
| NGAY_TTOAN | 45 | Chuỗi, 12 | Chưa thanh toán thì để trống, bổ sung sau |

### QT-KT-3.4. Bảng 1, chi phí

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| T_THUOC | 46 | Số, 15 | Tổng thuốc, dịch truyền, máu ở Bảng 2 và phần tương ứng của Bảng 3 |
| T_VTYT | 47 | Số, 15 | Tổng vật tư y tế ở Bảng 3 |
| T_TONGCHI_BV | 48 | Số, 15 | Tổng THANH_TIEN_BV của Bảng 2 và Bảng 3 |
| T_TONGCHI_BH | 49 | Số, 15 | Tổng THANH_TIEN_BH của Bảng 2 và Bảng 3 |
| T_BNTT | 50 | Số, 15 | Tổng T_BNTT của Bảng 2 và Bảng 3 |
| T_BNCCT_LK | 51 | Số, 15 | Lũy kế cùng chi trả trong năm, tra trước khi kết thúc lượt khám |
| T_BNCCT | 52 | Số, 15 | Tổng T_BNCCT của Bảng 2 và Bảng 3, trừ phần vượt 6 tháng lương cơ sở khi đủ điều kiện |
| T_BHTT | 53 | Số, 15 | Tổng T_BHTT của Bảng 2 và Bảng 3, cộng phần vượt nói trên nếu có |
| T_NGUONKHAC | 54 | Số, 15 | Tổng nguồn khác của Bảng 2 và Bảng 3 |
| T_BHTT_GDV | 55 | Số, 15 | Phần quỹ trả theo phí dịch vụ |
| NAM_QT | 56 | Số, 4 | Năm đề nghị thanh toán |
| THANG_QT | 57 | Số, 2 | Tháng đề nghị thanh toán |

### QT-KT-3.5. Bảng 1, mã cơ sở và thông tin khác

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_LOAI_KCB | 58 | Chuỗi, 10 | Theo QĐ 1804/QĐ-BYT; nhiều loại cách nhau bằng dấu chấm phẩy |
| MA_KHOA | 59 | Chuỗi, 50 | Theo QĐ 1804/QĐ-BYT |
| MA_CSKCB | 60 | Chuỗi, 5 | Bắt buộc |
| MA_KHUVUC | 61 | Chuỗi, 2 | K1, K2 hoặc K3 theo thẻ |
| CAN_NANG | 62 | Chuỗi, 6 | Kilôgam, dấu chấm thập phân, tối đa 2 chữ số lẻ |
| CAN_NANG_CON | 63 | Chuỗi, 100 | Gam; chỉ khi sinh con |
| NAM_NAM_LIEN_TUC | 64 | Chuỗi, 8 | yyyymmdd |
| NGAY_TAI_KHAM | 65 | Chuỗi, 50 | yyyymmdd; nhiều ngày cách nhau bằng dấu chấm phẩy |
| MA_HSBA | 66 | Chuỗi, 100 | Mã bệnh án hoặc phiếu khám ngoại trú |
| MA_TTDV | 67 | Chuỗi, 255 | Số giấy phép hành nghề của người đứng đầu hoặc người được ủy quyền; không có thì ghi số định danh |
| DU_PHONG | 68 | Chuỗi, không giới hạn | Chiều cao (cm) khi dùng để chẩn đoán, điều trị |

### QT-KT-3.6. Bảng 2, thông tin thuốc

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_LK | 1 | Chuỗi, 100 | Trùng Bảng 1 |
| STT | 2 | Số, 10 | Tăng dần |
| MA_THUOC | 3 | Chuỗi, 255 | Mã hoạt chất theo danh mục dùng chung |
| MA_PP_CHEBIEN | 4 | Chuỗi, 255 | Thuốc cổ truyền |
| MA_CSKCB_THUOC | 5 | Chuỗi, 10 | Khi thuốc lấy từ cơ sở khác |
| MA_NHOM | 6 | Số, 2 | Nhóm chi phí |
| TEN_THUOC | 7 | Chuỗi, 1024 | Theo số đăng ký |
| DON_VI_TINH | 8 | Chuỗi, 50 | Đơn vị nhỏ nhất đã dùng |
| HAM_LUONG | 9 | Chuỗi, 1024 | Theo hồ sơ thầu |
| DUONG_DUNG | 10 | Chuỗi, 4 | Mã đường dùng |
| DANG_BAO_CHE | 11 | Chuỗi, 1024 | Theo giấy đăng ký |
| LIEU_DUNG | 12 | Chuỗi, 1024 | Lượng mỗi lần, số lần, số ngày, kèm tổng mỗi ngày |
| CACH_DUNG | 13 | Chuỗi, 1024 | Lời dặn trên đơn hoặc y lệnh |
| SO_DANG_KY | 14 | Chuỗi, 255 | Không có khoảng trắng |
| TT_THAU | 15 | Chuỗi, 50 | Các phần cách nhau bằng dấu chấm phẩy |
| PHAM_VI | 16 | Số, 1 | 1 quỹ BHYT, 2 người bệnh tự trả, 3 đối tượng riêng |
| TYLE_TT_BH | 17 | Số, 3 | Không quy định tỷ lệ ghi 100; ngoài phạm vi ghi 0 |

### QT-KT-3.7. Bảng 2, số tiền, người chỉ định và thời gian

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| SO_LUONG | 18 | Số, 10 | Làm tròn 3 chữ số thập phân |
| DON_GIA | 19 | Số, 15 | Làm tròn 3 chữ số thập phân |
| THANH_TIEN_BV | 20 | Số, 15 | SO_LUONG nhân DON_GIA, làm tròn 2 chữ số |
| THANH_TIEN_BH | 21 | Số, 15 | SO_LUONG nhân DON_GIA nhân TYLE_TT_BH/100, làm tròn 2 chữ số |
| T_NGUONKHAC_NSNN | 22 | Số, 15 | Ngân sách nhà nước hỗ trợ |
| T_NGUONKHAC_VTNN | 23 | Số, 15 | Viện trợ nước ngoài |
| T_NGUONKHAC_VTTN | 24 | Số, 15 | Viện trợ trong nước |
| T_NGUONKHAC_CL | 25 | Số, 15 | Nguồn còn lại |
| T_NGUONKHAC | 26 | Số, 15 | Tổng bốn nguồn trên |
| MUC_HUONG | 27 | Số, 4 | Tối đa 4 ký tự |
| T_BNTT | 28 | Số, 15 | THANH_TIEN_BV trừ T_BHTT trừ T_BNCCT |
| T_BNCCT | 29 | Số, 15 | Phần cùng chi trả trong phạm vi hưởng |
| T_BHTT | 30 | Số, 15 | Phần đề nghị quỹ BHYT trả |
| MA_KHOA | 31 | Chuỗi, 50 | Khoa điều trị |
| MA_BAC_SI | 32 | Chuỗi, 255 | Số giấy phép hành nghề của người chỉ định |
| MA_DICH_VU | 33 | Chuỗi, 255 | Dịch vụ kèm theo |
| NGAY_YL | 34 | Chuỗi, 12 | yyyymmddHHMM |
| NGAY_TH_YL | 35 | Chuỗi, 12 | yyyymmddHHMM, thời điểm dùng thuốc tại cơ sở |
| MA_PTTT | 36 | Số, 1 | 1 phí dịch vụ, 2 định suất, 3 nhóm chẩn đoán |
| NGUON_CTRA | 37 | Số, 1 | Mã 1 đến 4 |
| VET_THUONG_TP | 38 | Số, 1 | Ghi 1 khi thuộc trường hợp vết thương tái phát |
| DU_PHONG | 39 | Chuỗi, không giới hạn | Dự phòng |

### QT-KT-3.8. Bảng 3, dịch vụ và vật tư

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_LK | 1 | Chuỗi, 100 | Trùng Bảng 1 |
| STT | 2 | Số, 10 | Tăng dần |
| MA_DICH_VU | 3 | Chuỗi, 50 | Mã dịch vụ, tiền khám, tiền giường |
| MA_PTTT_QT | 4 | Chuỗi, 255 | Khi có phẫu thuật, thủ thuật |
| MA_VAT_TU | 5 | Chuỗi, 255 | Chi tiết đến kích thước |
| MA_NHOM | 6 | Số, 2 | Nhóm chi phí; chi phí khác ghi 19 |
| GOI_VTYT | 7 | Chuỗi, 3 | G1, G2… khi có gói vật tư |
| TEN_VAT_TU | 8 | Chuỗi, 1024 | Tên thương mại |
| TEN_DICH_VU | 9 | Chuỗi, 1024 | Tên dịch vụ |
| MA_XANG_DAU | 10 | Chuỗi, 20 | Khi vận chuyển người bệnh |
| DON_VI_TINH | 11 | Chuỗi, 50 | Đơn vị tính |
| PHAM_VI | 12 | Số, 1 | 1 quỹ BHYT, 2 người bệnh tự trả, 3 đối tượng riêng |
| SO_LUONG | 13 | Số, 10 | Làm tròn 3 chữ số thập phân |
| DON_GIA_BV | 14 | Số, 15 | Giá của cơ sở |
| DON_GIA_BH | 15 | Số, 15 | Giá quỹ BHYT chấp nhận |
| TT_THAU | 16 | Chuỗi, 50 | Thông tin thầu vật tư |
| TYLE_TT_DV | 17 | Số, 3 | Tỷ lệ theo dịch vụ |
| TYLE_TT_BH | 18 | Số, 3 | Không quy định tỷ lệ ghi 100; ngoài phạm vi ghi 0 |

### QT-KT-3.9. Bảng 3, số tiền

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| THANH_TIEN_BV | 19 | Số, 15 | SO_LUONG nhân DON_GIA_BV nhân TYLE_TT_DV/100 |
| THANH_TIEN_BH | 20 | Số, 15 | SO_LUONG nhân DON_GIA_BH nhân TYLE_TT_DV/100 nhân TYLE_TT_BH/100 |
| T_TRANTT | 21 | Số, 15 | Trần thanh toán gói vật tư |
| MUC_HUONG | 22 | Số, 4 | Tối đa 4 ký tự |
| T_NGUONKHAC_NSNN | 23 | Số, 15 | Ngân sách nhà nước hỗ trợ |
| T_NGUONKHAC_VTNN | 24 | Số, 15 | Viện trợ nước ngoài |
| T_NGUONKHAC_VTTN | 25 | Số, 15 | Viện trợ trong nước |
| T_NGUONKHAC_CL | 26 | Số, 15 | Nguồn còn lại |
| T_NGUONKHAC | 27 | Số, 15 | Tổng bốn nguồn trên |
| T_BNTT | 28 | Số, 15 | THANH_TIEN_BV trừ T_BHTT trừ T_BNCCT |
| T_BNCCT | 29 | Số, 15 | THANH_TIEN_BH trừ T_BHTT |
| T_BHTT | 30 | Số, 15 | THANH_TIEN_BH nhân MUC_HUONG/100 |

### QT-KT-3.10. Bảng 3, người thực hiện, thời gian và mã khác

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_KHOA | 31 | Chuỗi, 50 | Khoa chỉ định |
| MA_GIUONG | 32 | Chuỗi, 50 | Khi có giường |
| MA_BAC_SI | 33 | Chuỗi, 255 | Số giấy phép hành nghề của người chỉ định |
| NGUOI_THUC_HIEN | 34 | Chuỗi, 255 | Số giấy phép hành nghề của người thực hiện; không có thì ghi số định danh |
| MA_BENH | 35 | Chuỗi, 100 | Mã ICD-10 của lý do chỉ định |
| MA_BENH_YHCT | 36 | Chuỗi, 150 | Dịch vụ y học cổ truyền |
| NGAY_YL | 37 | Chuỗi, 12 | yyyymmddHHMM |
| NGAY_TH_YL | 38 | Chuỗi, 12 | yyyymmddHHMM |
| NGAY_KQ | 39 | Chuỗi, 12 | yyyymmddHHMM |
| MA_PTTT | 40 | Số, 1 | 1 phí dịch vụ, 2 định suất, 3 nhóm chẩn đoán |
| VET_THUONG_TP | 41 | Số, 1 | Ghi 1 khi thuộc trường hợp vết thương tái phát |
| PP_VO_CAM | 42 | Số, 1 | Mã 1 đến 4 |
| VI_TRI_TH_DVKT | 43 | Số, 3 | Chờ danh mục của Bộ Y tế |
| MA_MAY | 44 | Chuỗi, 1024 | Nhiều máy cách nhau bằng dấu chấm phẩy |
| MA_HIEU_SP | 45 | Chuỗi, 255 | Khi vật tư có mã hiệu |
| TAI_SU_DUNG | 46 | Số, 1 | Ghi 1 khi dùng lại |
| DU_PHONG | 47 | Chuỗi, không giới hạn | Dự phòng |

### QT-KT-3.11. Bảng 4, kết quả cận lâm sàng

| Mục đích | Tra trường ghi gì, kiểu dữ liệu, tối đa bao nhiêu ký tự theo QĐ 3556/QĐ-BYT. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, IT |

| Trường | Chỉ tiêu | Kiểu, độ dài tối đa | Quy tắc kiểm tra |
|--------------------------|----------|--------------------|--------------------------------------------|
| MA_LK | 1 | Chuỗi, 100 | Trùng Bảng 1 |
| STT | 2 | Số, 10 | Tăng dần |
| MA_DICH_VU | 3 | Chuỗi, 50 | Trùng mã dịch vụ ở Bảng 3 |
| MA_CHI_SO | 4 | Chuỗi, 255 | Ưu tiên mã theo QĐ 1227/QĐ-BYT, sau đó QĐ 7603/QĐ-BYT |
| TEN_CHI_SO | 5 | Chuỗi, 255 | Cùng thứ tự ưu tiên như mã |
| GIA_TRI | 6 | Chuỗi, 255 | Giá trị của chỉ số |
| DON_VI_DO | 7 | Chuỗi, 50 | Chỉ số không có đơn vị thì để trống |
| MO_TA | 8 | Chuỗi, không giới hạn | Mô tả của người đọc kết quả |
| KET_LUAN | 9 | Chuỗi, không giới hạn | Để trống khi kết quả đã nằm ở GIA_TRI |
| NGAY_KQ | 10 | Chuỗi, 12 | yyyymmddHHMM |
| MA_BS_DOC_KQ | 11 | Chuỗi, 255 | Số giấy phép hành nghề của người đọc, duyệt kết quả |
| DU_PHONG | 12 | Chuỗi, không giới hạn | Dự phòng |

# 4. Lỗi thường gặp và cách sửa

### QT-KT-4.1. Lỗi XM-01: xuất XML khi bảng kê chưa chốt

| Mục đích | Xử lý lỗi XM-01. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Bảng kê của lượt khám chưa chốt.

**Cách xử lý:** Kiểm tra và chốt bảng kê, sau đó xuất lại.

**Lưu ý:** Đây là quy tắc của phần mềm.

### QT-KT-4.2. Lỗi XM-02: thiếu trường bắt buộc

| Mục đích | Xử lý lỗi XM-02. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Một trường bắt buộc đang trống, ví dụ MA_BENH_CHINH, SO_CCCD, NGAY_RA.

**Cách xử lý:** Xem tên trường trong thông báo, sửa ở màn hình nhập dữ liệu gốc, không gõ thẳng vào tệp XML.

Căn cứ: 3556/QĐ-BYT – Bảng 1, MA_BENH_CHINH, SO_CCCD

### QT-KT-4.3. Lỗi XM-03: sai kiểu dữ liệu, sai định dạng ngày hoặc quá độ dài

| Mục đích | Xử lý lỗi XM-03. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Ngày không đủ 12 ký tự, số có dấu phẩy, chuỗi dài hơn mức tối đa.

**Cách xử lý:** Đối chiếu danh mục trường ở phần 3. Kiểm tra trước ở QT-KT-1.2 xem quy tắc đang dùng có bị cũ không.

Căn cứ: 3556/QĐ-BYT – Bảng 1, NGAY_VAO, NGAY_RA

### QT-KT-4.4. Lỗi XM-04: tổng tiền không khớp

| Mục đích | Xử lý lỗi XM-04. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Tổng ở Bảng 1 khác tổng chi tiết của Bảng 2 và Bảng 3, thường do làm tròn hoặc còn dòng chưa cập nhật giá.

**Cách xử lý:** Kiểm từng dòng theo QT-KT-2.7, sửa dòng sai rồi để phần mềm tính lại tổng.

Căn cứ: 3556/QĐ-BYT – Bảng 1, T_TONGCHI_BH

### QT-KT-4.5. Lỗi XM-05: thời gian không hợp lý

| Mục đích | Xử lý lỗi XM-05. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Y lệnh trước giờ vào, kết quả trước giờ thực hiện.

**Cách xử lý:** Xem mốc nào sai. Sửa mốc nhập tay theo thời điểm thật. Mốc do phần mềm ghi thì không sửa, phải làm đính chính.

Căn cứ: 3556/QĐ-BYT – Bảng 3, NGAY_YL, NGAY_KQ

### QT-KT-4.6. Lỗi XM-06: thiếu hoặc sai mã người hành nghề

| Mục đích | Xử lý lỗi XM-06. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Nhân viên chưa khai số giấy phép hành nghề, hoặc người ký khác người ghi trong dữ liệu.

**Cách xử lý:** Bổ sung số giấy phép trong danh mục nhân viên. Người ký sai thì hủy ký hoặc đính chính.

Căn cứ: 3556/QĐ-BYT – Bảng 3, MA_BAC_SI

### QT-KT-4.7. Lỗi XM-07: hồ sơ chưa đủ chữ ký

| Mục đích | Xử lý lỗi XM-07. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Còn phiếu chưa ký đủ.

**Cách xử lý:** Mở phần tổng hợp hồ sơ, xem người ký tiếp theo của từng phiếu rồi nhắc đúng người (QT-KS-4.2).

**Lưu ý:** Đây là quy tắc của phần mềm.

### QT-KT-4.8. Lỗi XM-08: chẩn đoán nghi ngờ nằm ở bệnh kèm theo

| Mục đích | Xử lý lỗi XM-08. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** MA_BENH_KT chứa chẩn đoán nghi ngờ hoặc quá 12 mã.

**Cách xử lý:** Chuyển chẩn đoán đã loại trừ sang MA_BENH_KHAC.

Căn cứ: 3556/QĐ-BYT – Bảng 1, MA_BENH_KT, MA_BENH_KHAC

### QT-KT-4.9. Lỗi XM-09: dịch vụ cận lâm sàng không có kết quả

| Mục đích | Xử lý lỗi XM-09. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Thu ngân, bộ phận BHYT |

**Nguyên nhân:** Bảng 3 có dịch vụ nhưng Bảng 4 không có dòng tương ứng.

**Cách xử lý:** Nhập và ký kết quả. Dịch vụ không làm thì hủy chỉ định và hoàn tiền.

Căn cứ: 3556/QĐ-BYT – Bảng 4, MA_DICH_VU

### QT-KT-4.10. Hồ sơ bị trả về sau khi đã gửi

| Mục đích | Sửa đúng cách khi cơ quan BHXH từ chối hoặc trả hồ sơ. |
| ------------------ | ---------------------------------------------------------------------------------- |
| Vai trò | Bộ phận BHYT, Phòng Kế hoạch tổng hợp, bác sĩ |

**Các bước thực hiện**

1. Đọc lý do trả, xác định bảng và trường bị lỗi.
2. Xác định cơ quan BHXH đã duyệt giám định hay chưa.
3. Đính chính hồ sơ theo QT-KS-5.4, ký lại.
4. Xuất XML mới, chạy lại đủ năm lớp kiểm tra, rồi gửi lại.

**Lưu ý:** Không sửa riêng tệp XML. Dữ liệu trên cổng và trong hồ sơ phải giống nhau.

**Nguồn:** QT.KHTH.34 mục 6.3.
