# 01. Phạm vi Mini-HIS

Phiên bản 0.4, ngày 22/12/2026. Trạng thái: chờ học viên duyệt.

**Bản 0.4 đổi gì:** nhập thư mục tài liệu trên web, quản lý hiệu lực, hạn dùng, văn bản thay thế (đã có mã nguồn); mỗi đơn vị một bộ tài liệu; nội dung chưa rõ thì trợ lý trả lời không biết; chốt người ký năm phiếu; chỉ ký phiếu in và biểu mẫu, không ký XML.

**Bản 0.3 đổi gì:** thêm ký điện tử, tổng hợp hồ sơ, đơn thuốc đủ chuẩn; kiểm tra XML theo QĐ 3556; tách trợ lý thành dịch vụ dùng qua API. Thẻ kho chuyển sang để sau.

## 1. Mini-HIS là gì

Dự án có **hai phần mềm tách rời**, nói chuyện với nhau qua API (`09_API.md`):

- **Trợ lý RAG** (`src/`): đọc tài liệu, trả lời có trích dẫn. Dùng được cho nhiều HIS.
- **Mini-HIS** (`minihis/`): HIS đầu tiên gọi trợ lý.

Mini-HIS là phần mềm phòng khám ngoại trú có khám BHYT, chạy trên một máy, dùng dữ liệu tổng hợp. Mini-HIS không phải phần mềm cho trạm y tế: không có tiêm chủng, thai sản, dân số, hồ sơ sức khỏe cộng đồng. Mini-HIS tồn tại để **kiểm định trợ lý RAG**: người dùng làm việc thật trên phần mềm, gặp lỗi, hỏi trợ lý, và ta đo được trợ lý có giúp hay không.

Hệ quả cho mọi quyết định phạm vi: một chức năng chỉ được làm khi nó tạo ra **câu hỏi thao tác hoặc câu hỏi quy định** để hỏi trợ lý. Chức năng chỉ để "cho giống HIS thật" thì để sau.

## 2. Bảng chức năng (nguồn duy nhất về phạm vi)

Trạng thái chỉ nhận ba giá trị: `làm`, `để sau`, `bỏ`. Đợt 0 là phần đã có mã nguồn. Sửa bảng này rồi chạy `make pham-vi`.

| Mã | Phân hệ | Chức năng | Trạng thái | Đợt | Màn hình | HDSD |
|---|---|---|---|---|---|---|
| CN-TD-01 | Tiếp đón | Đăng ký khám | làm | 0 | SIM-TD-01 | QT-SIM-1.1, 1.2, 1.3 |
| CN-TD-02 | Tiếp đón | Danh sách tiếp đón | làm | 0 | SIM-TD-02 | QT-SIM-1.4, 1.5, 1.6, 1.7 |
| CN-TD-03 | Tiếp đón | Hẹn khám | làm | 0 | SIM-TD-03 | QT-SIM-1.8, 1.9, 1.10 |
| CN-KB-01 | Khám bệnh | Danh sách khám, gọi khám | làm | 0 | SIM-KB-01 | QT-SIM-2.1, 2.2 |
| CN-KB-02 | Khám bệnh | Khám lâm sàng, chẩn đoán ICD-10, xử trí | làm | 0 | SIM-KB-02 | QT-SIM-2.3, 2.4, 2.5, 2.6, 2.7 |
| CN-KB-03 | Khám bệnh | Chỉ định dịch vụ | làm | 0 | SIM-KB-03 | QT-SIM-3.1, 3.2, 3.3, 3.4, 3.5 |
| CN-KB-04 | Khám bệnh | Đơn thuốc | làm | 0 | SIM-KB-04 | QT-SIM-3.6, 3.7, 3.8, 3.9, 3.10, 3.11 |
| CN-KB-05 | Khám bệnh | Chuyển viện, nghỉ hưởng BHXH | làm | 0 | SIM-KB-05 | QT-SIM-4.1, 4.2 |
| CN-VP-01 | Viện phí | Thu tiền, tạm ứng, hủy phiếu thu | làm | 0 | SIM-VP-01 | QT-SIM-5.1, 5.2, 5.3, 5.4 |
| CN-VP-02 | Viện phí | Kiểm tra và chốt bảng kê BHYT | làm | 0 | SIM-VP-02 | QT-SIM-5.5, 5.6, 5.7, 5.8 |
| CN-HT-01 | Hệ thống | Danh mục và cấu hình quy tắc | làm | 0 | SIM-DM-01 | QT-SIM-6.1, 6.2, 6.3, 6.4, 6.5 |
| CN-HT-02 | Hệ thống | Gửi yêu cầu hỗ trợ | làm | 0 | SIM-HT-01 | QT-SIM-6.6, 6.7 |
| CN-TL-01 | Trợ lý | Hỏi đáp có trích dẫn, từ chối khi không chắc | làm | 0 | /tro-ly | - |
| CN-TL-02 | Trợ lý | Nguồn tài liệu: nhập thư mục trên web, duyệt, hiệu lực, hạn dùng, văn bản thay thế | làm | 0 | /nguon | - |
| CN-TL-04 | Trợ lý | Đọc tài liệu riêng của từng đơn vị, trả lời theo đơn vị được chọn | làm | 0 | /tro-ly | - |
| CN-TL-03 | Trợ lý | Thử nghiệm khả dụng, đo thời gian, SUS | làm | 0 | /thu-nghiem | - |
| CN-TH-01 | Tích hợp | Trợ lý chạy thành dịch vụ riêng, có API và khóa cho từng HIS | làm | 1 | - | - |
| CN-TH-02 | Tích hợp | Mini-HIS gọi trợ lý qua API, gửi kèm tình trạng hồ sơ không có danh tính | làm | 1 | - | - |
| CN-CL-01 | Cận lâm sàng | Tiếp nhận mẫu và phiếu thực hiện | làm | 1 | SIM-CL-01 | - |
| CN-CL-02 | Cận lâm sàng | Nhập, duyệt và xem kết quả | làm | 1 | SIM-CL-02 | - |
| CN-KY-01 | Ký điện tử | Nạp ảnh chữ ký, mã PIN, kiểm tra số nhân viên ký được | làm | 2 | SIM-KY-01 | - |
| CN-KY-02 | Ký điện tử | Ký và trình ký theo thứ tự, hộp chờ ký | làm | 2 | SIM-KY-02 | - |
| CN-KY-03 | Ký điện tử | Hủy ký, phiếu cập nhật, nhật ký ký | làm | 2 | SIM-KY-03 | - |
| CN-KB-06 | Khám bệnh | Đơn thuốc đủ chuẩn: số định danh, ký, gửi mô phỏng, in đơn và bảng kê | làm | 2 | - | - |
| CN-BA-01 | Bệnh án điện tử | Lập bệnh án cho người điều trị ngoại trú, gồm bệnh mạn tính | làm | 3 | SIM-BA-01 | - |
| CN-BA-04 | Bệnh án điện tử | Tổng hợp hồ sơ: số phiếu, số chữ ký, người trình, người ký tiếp | làm | 3 | SIM-BA-02 | - |
| CN-BA-02 | Bệnh án điện tử | Hoàn tất, khóa và mở lại hồ sơ để sửa | làm | 3 | SIM-BA-02 | - |
| CN-XB-01 | XML và báo cáo | Kiểm tra hồ sơ năm lớp và xuất XML mô phỏng theo QĐ 3556 | làm | 4 | SIM-XB-01 | - |
| CN-DU-01 | Dược | Nhập kho theo lô, hạn dùng | làm | 5 | SIM-DU-01 | - |
| CN-DU-02 | Dược | Cấp phát theo đơn đã ký | làm | 5 | SIM-DU-02 | - |
| CN-XB-02 | XML và báo cáo | Báo cáo hoạt động | làm | 5 | SIM-XB-02 | - |
| CN-DU-03 | Dược | Tồn kho và thẻ kho | để sau | - | SIM-DU-03 | - |
| CN-CL-03 | Cận lâm sàng | Kết nối máy xét nghiệm, LIS, PACS | bỏ | - | - | - |
| CN-DU-04 | Dược | Bán lẻ thuốc, dự trù, điều chuyển kho | bỏ | - | - | - |
| CN-XB-03 | XML và báo cáo | Gửi thật lên cổng giám định BHXH, hệ thống đơn thuốc quốc gia; hóa đơn điện tử | bỏ | - | - | - |
| CN-BA-03 | Bệnh án điện tử | Chữ ký số thật có chứng thư, lưu kho và mượn trả bệnh án | bỏ | - | - | - |
| CN-NT-01 | Nội trú | Nội trú, cấp cứu, phẫu thuật, tiêm chủng | bỏ | - | - | - |
| CN-KH-01 | Khách hàng | Gói khám, khuyến mãi, đặt lịch qua mạng | bỏ | - | - | - |

## 3. Vì sao xếp đợt như vậy (đề xuất của AI, cần duyệt)

| Đợt | Phần | Giá trị cho việc kiểm định trợ lý | Điều kiện để bắt đầu |
|---|---|---|---|
| 1 | API và cận lâm sàng | Chứng minh trợ lý dùng được cho nhiều HIS; tạo lỗi chéo giữa bác sĩ và phòng xét nghiệm | Học viên duyệt `09_API.md` |
| 2 | Ký điện tử, đơn thuốc đủ chuẩn | Câu hỏi "ai ký tiếp", "vì sao không ký được" | Học viên duyệt `quy_trinh_ky.csv` |
| 3 | Bệnh án và tổng hợp hồ sơ | Trợ lý trả lời theo tình trạng thật của hồ sơ đang mở | Đợt 2 xong |
| 4 | Kiểm tra XML | Mỗi lỗi XML vừa là câu hỏi thao tác vừa là câu hỏi quy định | Có bản gốc QĐ 3556, 1931, 3176 |
| 5 | Cấp phát thuốc, báo cáo | Ít câu hỏi quy định, làm cuối | Đợt 1 đến 4 xong |

Thứ tự 1 → 2 → 3 → 4 cũng là thứ tự nghiệp vụ: có kết quả thì mới ký, ký đủ mới hoàn tất hồ sơ, hồ sơ hoàn tất mới tạo XML (QT.KHTH.25 mục 6.4.5).

**Điểm cắt.** Còn 15 chức năng chưa code, cho một người làm. Phần kiểm định trợ lý mới là sản phẩm chính. Nếu đến ngày [cần bổ sung] mà Kho C chưa đủ 200 câu đã duyệt thì chuyển đợt 5 sang `để sau`. Đợt 2 và 3 không cắt, vì Bộ 1 chỉ kiểm định được khi phần mềm có ký.

## 4. Người dùng

| Vai trò | Dùng để |
|---|---|
| Tiếp đón | Đăng ký, hẹn, sửa thẻ BHYT |
| Bác sĩ | Khám, chỉ định, kê đơn, ký phiếu, lập bệnh án |
| Trưởng khoa | Ký duyệt bệnh án ngoại trú (đợt 2) |
| Đại diện đơn vị, lãnh đạo | Ký giấy nghỉ hưởng BHXH, giấy chuyển cơ sở (đợt 2) |
| Giám đốc Bệnh viện | Ký sau bác sĩ trên giấy hẹn khám lại (đợt 2) |
| Người quản lý nguồn | Nhập, duyệt tài liệu cho trợ lý |
| Kỹ thuật viên | Nhận mẫu, nhập kết quả (đợt 1) |
| Người duyệt kết quả | Duyệt kết quả cận lâm sàng (đợt 1) |
| Thu ngân | Thu tiền, chốt bảng kê, xuất XML |
| Dược sĩ | Nhập kho, cấp phát (đợt 5) |
| Quản trị | Danh mục, giá, quy tắc |
| Người tham gia thử nghiệm | Làm nhiệm vụ có và không có trợ lý |

Mini-HIS không có mật khẩu và không chặn màn hình theo vai trò. Riêng việc duyệt kết quả và **mọi thao tác ký** phải kiểm tra vai trò, mã PIN và thứ tự, vì đó là điều cần kiểm định.

## 5. Ràng buộc

- Chỉ dữ liệu tổng hợp. CSDL HIS AIO thật chỉ để tham khảo, chỉ `SELECT`.
- Chạy cục bộ, không gọi dịch vụ bên ngoài. Mini-HIS và trợ lý gọi nhau trong máy hoặc trong mạng nội bộ.
- Ảnh chữ ký là ảnh vẽ giả. Không nạp ảnh chữ ký, số giấy phép hành nghề của người thật.
- Trợ lý không truy cập CSDL của HIS. HIS chủ động gửi tình trạng hồ sơ, không kèm danh tính.
- Chỉ ký phiếu in và biểu mẫu. Không ký số dữ liệu XML.
- Trợ lý chỉ đọc nguồn đã duyệt và còn hiệu lực. Không rõ thì trả lời không biết.
- XML, chữ ký, mức hưởng đều là mô phỏng và phải ghi rõ trên màn hình, trên file xuất.

## 6. Giả định và câu còn mở

| # | Vấn đề | Đang giả định | Ai trả lời |
|---|---|---|---|
| 1 | GVHD có đồng ý phần Mini-HIS lớn thêm không | Đồng ý, vì trợ lý vẫn là sản phẩm chính | GVHD |
| 2 | Phòng xét nghiệm tách người nhập và người duyệt | Có, hai người khác nhau | Học viên |
| 3 | Bác sĩ có được kết thúc khám khi còn dịch vụ chưa có kết quả | Không, trừ dịch vụ thu khác | Học viên |
| 4 | Phát thuốc trước hay sau khi thu tiền | Sau khi thu tiền | Học viên |
| 5 | Mẫu bệnh án ngoại trú áp dụng | Theo TT 32/2023/TT-BYT | Học viên tải văn bản |
| 6 | Mã cơ sở KBCB, mã khoa, mã loại hình trong XML | Mã giả lập, chờ QĐ 1804/QĐ-BYT | Học viên tải văn bản |
| 7 | Văn bản cho phép dùng tài liệu VNPT, DTMed, bệnh viện | Đã có cho VNPT, DTMed; được dùng bộ quy trình EMR mẫu, không ghi tên bệnh viện (học viên xác nhận 22/12/2026) | Học viên bổ sung vào `nguon/README.md` |
| 8 | Thứ tự ký lấy từ bản dự thảo quy trình EMR, chưa ghi ngày ban hành | Dùng tạm, đổi trong `quy_trinh_ky.csv` khi có bản chính thức | Phòng KHTH |
| 9 | Giấy hẹn khám lại cần Giám đốc ký: mỗi lượt có hẹn đều chờ Giám đốc | Làm đúng như đã chốt: bác sĩ, rồi Giám đốc. Đổi được trong `quy_trinh_ky.csv` | Học viên |
| 10 | Người duyệt kết quả phải khác người nhập | Có, dù quy trình bệnh viện không ghi | Học viên |
