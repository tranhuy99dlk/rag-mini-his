# 05. Testcase

Cột "Tự động" ghi tên hàm trong `tests/`. "Chưa" nghĩa là chưa có kiểm thử tự động, phải bấm tay. "Chờ code" là chức năng chưa làm. Loại: BT bình thường, L lỗi, B biên, Q quyền.

## Phần đã có

| Mã | Chức năng | Loại | Tình huống | Mong đợi | Tự động |
|---|---|---|---|---|---|
| TC-TD-01.1 | CN-TD-01 | BT | Đăng ký người bệnh mới có thẻ BHYT | Có lượt khám và số thứ tự | test_full_visit |
| TC-TD-01.2 | CN-TD-01 | L | Thiếu Họ và tên hoặc thẻ không đủ 15 ký tự | Không lưu, báo ô sai | Chưa |
| TC-TD-01.3 | CN-TD-01 | B | Thẻ hết hạn đúng ngày hôm trước | Vẫn đăng ký được, có cảnh báo | Chưa |
| TC-TD-02.1 | CN-TD-02 | BT | Chuyển BHYT sang Dịch vụ khi thẻ hết hạn | Hết lỗi BK-03 | test_study_tasks_solvable |
| TC-TD-03.1 | CN-TD-03 | L | Đặt hẹn ngày đã qua | Bị chặn | Chưa |
| TC-KB-01.1 | CN-KB-01 | BT | Gọi khám | Chuyển sang Đang khám | test_full_visit |
| TC-KB-02.1 | CN-KB-02 | L | Kết thúc khám khi chưa có xử trí | Báo BK-07 | test_full_visit |
| TC-KB-02.2 | CN-KB-02 | L | Lượt khám có mã ICD-10 hết hiệu lực | Báo BK-02, sửa được | test_study_tasks_solvable |
| TC-KB-03.1 | CN-KB-03 | L | Sửa dòng dịch vụ đã thu tiền | Báo UI-01 | test_study_tasks_solvable |
| TC-KB-03.2 | CN-KB-03 | BT | Dùng mẫu chỉ định | Thêm đủ dịch vụ trong mẫu | Chưa |
| TC-KB-04.1 | CN-KB-04 | L | Thiếu số ngày | Báo DT-01 | test_full_visit |
| TC-KB-04.2 | CN-KB-04 | L | Kê 45 ngày, không thuộc Phụ lục VII | Báo DT-02 | test_full_visit |
| TC-KB-04.3 | CN-KB-04 | B | Kê đúng 30 ngày; đúng 90 ngày có tick Phụ lục VII; 91 ngày | Được; được; báo DT-02 | Chưa |
| TC-KB-04.4 | CN-KB-04 | L | Trẻ dưới 72 tháng chưa có cân nặng | Báo DT-03, nhập cân nặng thì kê được | test_study_tasks_solvable |
| TC-KB-05.1 | CN-KB-05 | B | Nghỉ 31 ngày | Báo NB-01 | test_full_visit |
| TC-KB-05.2 | CN-KB-05 | BT | Lập và xem trước giấy chuyển viện | Giấy hiện đủ nơi đến, lý do | Chưa |
| TC-VP-01.1 | CN-VP-01 | BT | Thu tiền rồi hủy phiếu thu | Dòng trở về Chưa thu | test_full_visit |
| TC-VP-02.1 | CN-VP-02 | L | Chốt khi còn khoản chưa thu | Bị chặn | test_full_visit |
| TC-VP-02.2 | CN-VP-02 | BT | Chốt, sửa bị chặn, mở chốt | Báo UI-02, sau đó sửa được | test_full_visit |
| TC-VP-02.3 | CN-VP-02 | L | Đơn giá lệch khung giá | Báo BK-05, cập nhật giá thì hết | test_study_tasks_solvable |
| TC-HT-01.1 | CN-HT-01 | BT | Đổi giá, tắt một quy tắc | Giá mới áp dụng, quy tắc không báo nữa | Chưa |
| TC-HT-02.1 | CN-HT-02 | BT | Gửi yêu cầu hỗ trợ | Có trong danh sách | Chưa |
| TC-TL-01.1 | CN-TL-01 | L | LLM bịa nguồn, con số, số hiệu | Không hiển thị, dùng câu từ chối | test_bad_answers_blocked |
| TC-TL-01.2 | CN-TL-01 | BT | Câu hỏi có họ tên, số thẻ | Nhật ký không chứa thông tin đó | test_log_has_no_pii |
| TC-TL-01.3 | CN-TL-01 | L | Hỏi liều thuốc, thời tiết | Từ chối, không gọi LLM | test_out_of_scope_never_calls_llm |
| TC-TL-02.1 | CN-TL-02 | B | Tra cứu trước và sau ngày thay thông tư | Dùng đúng văn bản của ngày đó | test_as_of_switches_document |
| TC-TL-02.2 | CN-TL-02 | L | Hỏi văn bản cũ, chưa có bản thay thế trong kho | Từ chối, nêu văn bản thay thế | test_expired_doc_without_successor_refused |
| TC-TL-01.4 | CN-TL-01 | L | Hỏi đúng chỗ tài liệu ghi [xx]; hỏi giá, tên giám đốc, giờ căng tin | "Tôi không biết", nêu lý do | test_says_dont_know |
| TC-TL-02.3 | CN-TL-02 | BT | Nhập thư mục, duyệt, áp dụng, hỏi | Trả lời đúng mục; không lấy nhầm ngày hiệu lực của luật được trích dẫn | test_import_review_ask |
| TC-TL-02.4 | CN-TL-02 | BT | Nhập bản 2.0 của quy trình đã có | Bản cũ hết hiệu lực đúng ngày; hỏi theo ngày cũ vẫn ra bản cũ | test_new_version_replaces_old |
| TC-TL-02.5 | CN-TL-02 | L | Tài liệu đơn vị quá hạn dùng | Không biết, có báo hết hiệu lực | test_expired_unit_document_not_used |
| TC-TL-02.6 | CN-TL-02 | Q | Nhập từ trang web khác, đường dẫn lạ, file hỏng, trùng | Bị chặn hoặc báo rõ | test_import_guards |
| TC-TL-02.7 | CN-TL-02 | BT | Nhập tên cần ẩn | Kho và sổ không còn tên đó | test_hide_names |
| TC-TL-02.8 | CN-TL-02 | BT | Nhập file .xlsx hai sheet, hỏi một ô ở sheet thứ hai | Trả lời đúng, trích dẫn ghi tên sheet và dòng | test_excel_sheet_and_row_cited |
| TC-TL-02.9 | CN-TL-02 | BT | Nhập PDF ảnh quét tiếng Việt có dấu | Đọc được, nguồn ghi "chữ nhận dạng", chờ duyệt | test_scanned_pdf_read_marked_and_blurry_page_skipped |
| TC-TL-02.10 | CN-TL-02 | L | Máy chưa cài công cụ nhận dạng chữ, hoặc trang quét mờ | Báo rõ lý do, không nạp trang đó | test_scanned_pdf_errors_are_explained |
| TC-TL-02.11 | CN-TL-02 | Q | Văn bản pháp quy bản quét chưa có người kiểm tra | Không duyệt được | test_scanned_legal_document_needs_checked_dates |
| TC-TL-04.1 | CN-TL-04 | L | Hỏi đơn vị chưa có tài liệu | Báo cần nhập và duyệt | test_import_review_ask |
| TC-TL-03.1 | CN-TL-03 | BT | Làm nhiệm vụ ở hai điều kiện | Điều kiện đối chứng không gọi được trợ lý | test_study_flow_and_report |
| TC-TH-01.1 | CN-TH-01 | Q | Gọi trợ lý không có khóa hoặc sai khóa | Bị từ chối 401 | test_v1_needs_key |
| TC-TH-01.2 | CN-TH-01 | BT | Xóa `minihis/`, chạy trợ lý | Trả lời được | test_assistant_runs_without_minihis |
| TC-TH-01.3 | CN-TH-01 | Q | Khóa của HIS thứ hai hỏi tài liệu của HIS thứ nhất | Không trả về tài liệu đó | test_each_his_sees_only_its_documents |
| TC-TH-02.1 | CN-TH-02 | L | Tắt trợ lý rồi khám, thu tiền | Mini-HIS chạy bình thường, nút trợ lý báo chưa kết nối | test_his_runs_without_assistant |
| TC-TH-02.2 | CN-TH-02 | L | Gói tin có trường ho_ten | Trợ lý từ chối 422 | test_unknown_fields_rejected |
| TC-TH-02.3 | CN-TH-02 | BT | Hồ sơ cần 6 chữ ký, đã có 5 | Trả lời 5/6 và nêu vai trò ký tiếp | test_record_summary_counted_by_program |

## Phần chờ code

| Mã | Chức năng | Loại | Tình huống | Mong đợi | Tự động |
|---|---|---|---|---|---|
| TC-CL-01.1 | CN-CL-01 | BT | Nhận mẫu đạt | Phiếu sang Đã nhận mẫu | Chờ code |
| TC-CL-01.2 | CN-CL-01 | L | Mẫu không đạt, không ghi lý do | Bị chặn | Chờ code |
| TC-CL-01.3 | CN-CL-01 | L | Đối tượng Dịch vụ chưa thu tiền | Báo KQ-03 | Chờ code |
| TC-CL-02.1 | CN-CL-02 | B | Giá trị bằng đúng cận trên khoảng tham chiếu; lớn hơn một đơn vị nhỏ nhất | Không đánh dấu; đánh dấu cao | Chờ code |
| TC-CL-02.2 | CN-CL-02 | Q | Người nhập tự duyệt | Báo KQ-04 | Chờ code |
| TC-CL-02.3 | CN-CL-02 | L | Bác sĩ mở kết quả chưa duyệt | Chỉ thấy "Chờ duyệt" (KQ-01) | Chờ code |
| TC-CL-02.4 | CN-CL-02 | L | Kết thúc khám khi còn một xét nghiệm chưa duyệt | Báo KQ-02, nêu tên xét nghiệm | Chờ code |
| TC-XB-02.1 | CN-XB-02 | BT | Báo cáo thu tiền có phiếu đã hủy | Không tính phiếu hủy | Chờ code |
| TC-DU-01.1 | CN-DU-01 | L | Xóa phiếu nhập đã có thuốc xuất | Báo KH-04 | Chờ code |
| TC-DU-02.1 | CN-DU-02 | BT | Hai lô, lô hết hạn sớm không đủ số lượng | Lấy hết lô sớm, phần còn lại lấy lô sau | Chờ code |
| TC-DU-02.2 | CN-DU-02 | B | Lô hết hạn đúng hôm nay | [cần xác nhận: còn dùng được trong ngày hay không] | Chờ code |
| TC-DU-02.3 | CN-DU-02 | L | Phát khi chưa thu tiền; phát quá tồn | Báo KH-03; KH-01 | Chờ code |
| TC-KY-01.1 | CN-KY-01 | BT | Nạp 5 ảnh đặt tên theo mã nhân viên, một tệp sai mã | Gắn 4, báo 1 tệp sai | Chờ code |
| TC-KY-01.2 | CN-KY-01 | L | Một ảnh gắn cho hai người | Cảnh báo trùng | Chờ code |
| TC-KY-01.3 | CN-KY-01 | B | Vai trò đại diện đơn vị không có ai sẵn sàng ký | Cảnh báo vai trò trống | Chờ code |
| TC-KY-02.1 | CN-KY-02 | BT | Bác sĩ ký giấy nghỉ hưởng BHXH | Phiếu vào hộp chờ của đại diện đơn vị | Chờ code |
| TC-KY-02.2 | CN-KY-02 | L | Đại diện đơn vị ký trước bác sĩ | Báo KY-02 | Chờ code |
| TC-KY-02.3 | CN-KY-02 | Q | Kỹ thuật viên ký đơn thuốc | Báo KY-01 | Chờ code |
| TC-KY-02.4 | CN-KY-02 | L | Sai mã PIN 5 lần | Tạm khóa ký, ghi nhật ký | Chờ code |
| TC-KY-02.5 | CN-KY-02 | L | Sửa thẳng nội dung phiếu đã ký trong CSDL | Báo chữ ký không khớp nội dung | Chờ code |
| TC-KY-03.1 | CN-KY-03 | BT | Hủy ký phiếu chỉ định chưa làm, sửa, ký lại | Nhật ký có cả hai lần ký | Chờ code |
| TC-KY-03.2 | CN-KY-03 | L | Hủy ký phiếu chỉ định đã có kết quả | Báo KY-04, cho lập phiếu cập nhật | Chờ code |
| TC-KY-03.3 | CN-KY-03 | B | Phiếu hai chữ ký, người ký bước 1 hủy | Bước 2 mất hiệu lực, phải ký lại | Chờ code |
| TC-KB-06.1 | CN-KB-06 | L | Kê đơn cho trẻ 71 tháng tuổi, thiếu người đưa đi khám | Báo lỗi | Chờ code |
| TC-KB-06.2 | CN-KB-06 | B | Trẻ đúng 72 tháng tuổi | Không bắt buộc | Chờ code |
| TC-KB-06.3 | CN-KB-06 | L | Gửi đơn mô phỏng bị lỗi | Trạng thái lỗi, gửi lại được | Chờ code |
| TC-BA-01.1 | CN-BA-01 | BT | Người bệnh tăng huyết áp tái khám lần 2 | Vào cùng bệnh án, tự lấy dữ liệu đã có | Chờ code |
| TC-BA-04.1 | CN-BA-04 | BT | Lượt khám có 1 xét nghiệm, 1 đơn, 1 giấy nghỉ hưởng BHXH | 5 phiếu, 6 chữ ký | Chờ code |
| TC-BA-04.2 | CN-BA-04 | BT | Mới có bác sĩ ký giấy nghỉ | Giấy nghỉ: ký một phần 1/2, người trình là bác sĩ, người ký tiếp là đại diện đơn vị | Chờ code |
| TC-BA-02.1 | CN-BA-02 | L | Hoàn tất khi kết quả xét nghiệm chưa ký | Báo HB-01, nêu phiếu và người ký | Chờ code |
| TC-BA-02.2 | CN-BA-02 | BT | Mở lại, sửa, ký lại | Có phiên bản 1.0 và 1.1 | Chờ code |
| TC-XB-01.1 | CN-XB-01 | L | Xuất khi thiếu một chữ ký | Báo XM-07 | Chờ code |
| TC-XB-01.2 | CN-XB-01 | BT | Hồ sơ hợp lệ | T_TONGCHI_BH bằng tổng THANH_TIEN_BH của Bảng 2 và Bảng 3 | Chờ code |
| TC-XB-01.3 | CN-XB-01 | L | Thiếu MA_BENH_CHINH | Báo XM-02, nêu tên trường | Chờ code |
| TC-XB-01.4 | CN-XB-01 | B | MA_BENH_KT có 12 mã; 13 mã | Được; báo XM-08 | Chờ code |
| TC-XB-01.5 | CN-XB-01 | B | MA_TTDV dài 11 ký tự | Được theo QĐ 3556 (bảng cũ giới hạn 10) | Chờ code |
| TC-XB-01.6 | CN-XB-01 | L | NGAY_YL trước NGAY_VAO một phút | Báo XM-05 | Chờ code |
| TC-XB-01.7 | CN-XB-01 | L | Có xét nghiệm ở Bảng 3, không có ở Bảng 4 | Báo XM-09 | Chờ code |
| TC-KY-02.6 | CN-KY-02 | BT | Bác sĩ ký giấy hẹn khám lại | Phiếu vào hộp chờ của Giám đốc | Chờ code |
