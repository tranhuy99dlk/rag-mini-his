# 02. Yêu cầu chức năng

Mỗi yêu cầu có mã `YC-…`, thuộc một chức năng trong `01_PHAM_VI.md`. Cột "Nguồn" theo mã trong `nguon/README.md`; "Đề xuất" là phần AI đề xuất, cần học viên duyệt. Đợt 0 mô tả đúng phần mềm hiện có. Đợt 1–5 là đặc tả, chưa có mã nguồn.

## Đợt 0: phần đã có

### CN-TD-01 Đăng ký khám
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TD-01.1 | Tạo người bệnh mới; bắt buộc Họ và tên, Ngày sinh | N1 |
| YC-TD-01.2 | Tìm và tiếp nhận lại người bệnh cũ, không tạo mã mới | N1 |
| YC-TD-01.3 | Đối tượng BHYT: thẻ đủ 15 ký tự, có hạn từ và hạn đến; mức hưởng giả lập lấy theo ký tự thứ ba | N3, Đề xuất |
| YC-TD-01.4 | Cảnh báo khi thẻ không còn giá trị tại ngày khám, vẫn cho đăng ký | Đề xuất |

### CN-TD-02 Danh sách tiếp đón
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TD-02.1 | Lọc theo ngày, mã hoặc họ tên; xem lại phiếu đăng ký | N1 |
| YC-TD-02.2 | Sửa hạn thẻ và đối tượng khi bảng kê chưa chốt; chuyển sang Dịch vụ thì các dòng chưa thu tự bỏ BHYT chi trả | N1, Đề xuất |

### CN-TD-03 Hẹn khám
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TD-03.1 | Đặt hẹn, hủy hẹn, tiếp nhận từ lịch hẹn; không đặt hẹn vào ngày đã qua | N1 |

### CN-KB-01 Danh sách khám, gọi khám
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-KB-01.1 | Lọc theo ngày, phòng, trạng thái; gọi khám chuyển lượt sang Đang khám | N1 |

### CN-KB-02 Khám lâm sàng
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-KB-02.1 | Nhập sinh hiệu, bệnh sử, chẩn đoán ICD-10; mỗi lượt có một chẩn đoán chính | N1 |
| YC-KB-02.2 | Không nhận mã ICD-10 hết hiệu lực (BK-02) | N7 |
| YC-KB-02.3 | Kết thúc khám phải có xử trí (BK-07) và chẩn đoán chính (BK-01) | N1, N7 |
| YC-KB-02.4 | Xem các lần khám trước | N1 |

### CN-KB-03 Chỉ định dịch vụ
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-KB-03.1 | Thêm từng dịch vụ hoặc theo mẫu; giá lấy theo khung giá tại ngày khám | N1 |
| YC-KB-03.2 | Đặt hoặc bỏ BHYT chi trả từng dòng; không sửa, xóa dòng đã thu tiền (UI-01) | N1, N4 |

### CN-KB-04 Đơn thuốc
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-KB-04.1 | Kê đơn tại quầy (có tính tiền) hoặc mua ngoài (không tính tiền); dùng lại đơn cũ | N1 |
| YC-KB-04.2 | Bắt buộc liều mỗi lần, số lần, số ngày (DT-01) | N8: TT 26/2025, Điều 6, Khoản 6 |
| YC-KB-04.3 | Tối đa 30 ngày; tối đa 90 ngày với bệnh thuộc Phụ lục VII (DT-02) | N8: TT 26/2025, Điều 6, Khoản 8 |
| YC-KB-04.4 | Trẻ dưới 72 tháng tuổi phải có cân nặng (DT-03) | N8: TT 26/2025, Điều 6, Khoản 4 |

### CN-KB-05 Chuyển viện, nghỉ hưởng BHXH
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-KB-05.1 | Lưu và xem trước giấy chuyển viện; bắt buộc nơi đến, lý do | N1 |
| YC-KB-05.2 | Lưu và xem trước giấy nghỉ hưởng BHXH; mỗi lần cấp không quá 30 ngày (NB-01) | N8: TT 25/2025, Phụ lục II, Mẫu số 07 |

### CN-VP-01 Thu tiền
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-VP-01.1 | Thu phần người bệnh trả, thu tạm ứng, hủy phiếu thu khi bảng kê chưa chốt | N1, N4 |

### CN-VP-02 Kiểm tra và chốt bảng kê
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-VP-02.1 | Kiểm tra theo các quy tắc BK-01 đến BK-07, mỗi lỗi có cách sửa và căn cứ | N1, N7, Đề xuất |
| YC-VP-02.2 | Chỉ chốt khi hết lỗi và đã thu đủ tiền; đã chốt thì không sửa được lượt khám (UI-02); mở chốt được | N3, Đề xuất |

### CN-HT-01 Danh mục và cấu hình quy tắc
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-HT-01.1 | Tra cứu dịch vụ, thuốc, ICD-10, nhân viên; đổi giá có hiệu lực từ ngày làm việc; khóa mục | N1 |
| YC-HT-01.2 | Bật, tắt từng quy tắc kiểm tra | Đề xuất |

### CN-HT-02 Gửi yêu cầu hỗ trợ
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-HT-02.1 | Ghi yêu cầu hỗ trợ kèm màn hình, loại, đã hỏi trợ lý hay chưa | Đề xuất |

### CN-TL-01 Hỏi đáp
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TL-01.1 | Mọi câu trả lời có trích dẫn mở xem được đoạn gốc; không đủ tin cậy thì dùng câu từ chối chuẩn | NGUYEN_TAC P3, P4 |
| YC-TL-01.2 | Che thông tin cá nhân trước khi xử lý và ghi nhật ký | NGUYEN_TAC P2 |
| YC-TL-01.4 | Trả lời "Tôi không biết" khi: không có tài liệu, tài liệu hết hiệu lực hoặc chưa duyệt, đúng chỗ được hỏi còn để trống, hoặc tài liệu không nêu loại thông tin được hỏi; kèm lý do | Yêu cầu học viên 22/12/2026 |
| YC-TL-01.5 | Không trả lời danh tính, liên lạc của cá nhân, mật khẩu | NGUYEN_TAC P2 |
| YC-TL-01.3 | Câu hỏi lai trả lời cả phần thao tác và phần căn cứ | NGUYEN_TAC 6.1 |

### CN-TL-02 Nguồn tài liệu
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TL-02.1 | Chọn cả thư mục trên trang web, gồm thư mục con; đọc .docx, .pdf có chữ, .pdf ảnh quét, .xlsx, .md, .txt; báo rõ file nào không đọc được và vì sao | Yêu cầu học viên 22/12/2026 |
| YC-TL-02.2 | Tự gợi ý số hiệu, tên, ngày ban hành, ngày hiệu lực, văn bản bị thay thế; người quản lý sửa và duyệt trước khi trợ lý dùng | Như trên |
| YC-TL-02.3 | Mỗi nguồn hiện tình trạng: đang hiệu lực, sắp hết hạn (còn 30 ngày), hết hiệu lực, chưa đến ngày, thiếu ngày, chờ duyệt, ngừng dùng; xem được tại một ngày bất kỳ | Như trên |
| YC-TL-02.4 | Duyệt văn bản mới có ghi "thay thế cho" thì văn bản cũ tự hết hiệu lực từ ngày văn bản mới có hiệu lực | Như trên |
| YC-TL-02.5 | Nhập bản mới của tài liệu đã có thì tự đề nghị thay bản cũ; trùng nội dung thì bỏ qua | Đề xuất |
| YC-TL-02.6 | Chỉ dùng văn bản có hiệu lực tại ngày tra cứu; báo văn bản thay thế và dẫn chiếu lỗi thời | NGUYEN_TAC P5 |
| YC-TL-02.7 | Ẩn tên đơn vị trong câu trả lời theo danh sách do người quản lý nhập; bỏ trang bìa có tên người soạn | Yêu cầu học viên |
| YC-TL-02.8 | Đọc .xlsx: mỗi sheet là một mục, giữ dòng tiêu đề cho từng nhóm dòng; trích dẫn ghi tên sheet và số dòng | Yêu cầu học viên 22/12/2026, ADR-0008 |
| YC-TL-02.9 | PDF ảnh quét được nhận dạng chữ chạy cục bộ; nguồn ghi rõ "chữ nhận dạng", trang có độ tin cậy thấp được đánh dấu để người quản lý đối chiếu trước khi duyệt | Như trên |
| YC-TL-02.10 | Văn bản pháp quy chỉ có bản quét: số hiệu, ngày hiệu lực phải được người kiểm tra ghi vào sổ trước khi duyệt; phần mềm không tự lấy từ chữ nhận dạng | NGUYEN_TAC 3.2, ADR-0008 |

### CN-TL-04 Tài liệu theo đơn vị
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TL-04.1 | Mỗi đơn vị một bộ tài liệu, không lẫn nhau; văn bản pháp quy dùng chung | Yêu cầu học viên |
| YC-TL-04.2 | Trích dẫn ghi mã tài liệu và số mục, thêm số trang nếu là PDF | NGUYEN_TAC P3 |

### CN-TL-03 Thử nghiệm khả dụng
| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-TL-03.1 | Hai điều kiện có và không có trợ lý, đổi thứ tự theo người; tự bấm giờ và tự kiểm kết quả | Đề xuất |

## Đợt 1: API và cận lâm sàng

### CN-TH-01 Trợ lý thành dịch vụ riêng
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-TH-01.1 | Trợ lý chạy được khi không có Mini-HIS; `src/` không gọi mã của `minihis/` | Xóa thư mục `minihis/` vẫn chạy và trả lời được | Yêu cầu học viên 22/12/2026 |
| YC-TH-01.2 | API đúng `09_API.md`, có phiên bản trong đường dẫn | Kiểm thử gọi đủ các đường dẫn | Như trên |
| YC-TH-01.3 | Mỗi HIS có khóa và bộ tài liệu riêng; HIS này không tra được tài liệu của HIS kia | Hai khóa, hai kho, kết quả tách biệt | Đề xuất |

### CN-TH-02 Mini-HIS gọi trợ lý qua API
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-TH-02.1 | Mini-HIS chỉ biết địa chỉ và khóa của trợ lý; trợ lý tắt thì Mini-HIS vẫn dùng bình thường | Tắt trợ lý, khám bệnh không lỗi | Đề xuất |
| YC-TH-02.2 | Khi hỏi từ một hồ sơ, gửi kèm tình trạng ký và lỗi XML; không gửi họ tên, số thẻ, số định danh, chẩn đoán | Trợ lý từ chối gói tin có trường ngoài danh sách | NGUYEN_TAC P2 |
| YC-TH-02.3 | Con số về hồ sơ do chương trình tính, không để LLM tự đếm | Số trong câu trả lời bằng số trong gói tin | Đề xuất |

### CN-CL-01 Tiếp nhận mẫu và phiếu thực hiện
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-CL-01.1 | Danh sách phiếu theo ngày, loại (xét nghiệm, chẩn đoán hình ảnh, thủ thuật), trạng thái | Lọc được từng trạng thái | N2, N3 |
| YC-CL-01.2 | Nhận mẫu: ghi thời điểm, người nhận, tình trạng mẫu Đạt hoặc Không đạt; mẫu không đạt thì trả về chờ lấy lại, có lý do | Phiếu đổi trạng thái, bác sĩ thấy trạng thái mới | N4, N5 |
| YC-CL-01.3 | Đối tượng Dịch vụ phải thu tiền trước khi thực hiện (KQ-03); đối tượng BHYT thì không | Bị chặn và báo đúng mã | N3, N4 |

### CN-CL-02 Nhập, duyệt và xem kết quả
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-CL-02.1 | Xét nghiệm: nhập theo từng chỉ số, có đơn vị và khoảng tham chiếu; tự đánh dấu cao, thấp | Giá trị ngoài khoảng có dấu | N2, N5 |
| YC-CL-02.2 | Chẩn đoán hình ảnh, thủ thuật: nhập mô tả và kết luận, có mẫu nhập nhanh | Lưu và in được phiếu kết quả | N2, N4 |
| YC-CL-02.3 | Người duyệt khác người nhập (KQ-04); bỏ duyệt phải ghi lý do; từ đợt 2, duyệt đồng thời là ký phiếu kết quả | Tự duyệt bị chặn | N4, Đề xuất |
| YC-CL-02.4 | Bác sĩ chỉ xem được kết quả đã duyệt (KQ-01) | Kết quả chưa duyệt hiện "Chờ duyệt", không hiện số | N4 |
| YC-CL-02.5 | Không kết thúc khám khi còn dịch vụ chưa có kết quả đã duyệt (KQ-02), trừ tiền khám và thu khác | Bị chặn, báo tên dịch vụ còn thiếu | N4 |

Ảnh hưởng tới phần đã có: YC-CL-02.5 đổi điều kiện kết thúc khám của CN-KB-02, nên phải bổ sung kết quả đã duyệt vào dữ liệu mẫu để năm nhiệm vụ thử nghiệm vẫn làm được.

## Đợt 2: ký điện tử và đơn thuốc đủ chuẩn

Bảng ai ký, thứ tự nào: `docs/bo_tai_lieu/quy_trinh_ky.csv`. Phần mềm đọc thẳng bảng này, nên bệnh viện khác chỉ cần thay file.

### CN-KY-01 Chữ ký của nhân viên
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-KY-01.1 | Nạp ảnh chữ ký PNG, JPG cho từng người hoặc nhiều người theo tên tệp là mã nhân viên; xem trước khi lưu | Tệp sai mã bị báo, không gắn nhầm | Yêu cầu học viên |
| YC-KY-01.2 | Nhân viên tự đặt mã PIN; phần mềm chỉ lưu mã băm | Quản trị không xem được PIN | N9: QT.28 mục 5.1 |
| YC-KY-01.3 | Kiểm tra số lượng: sẵn sàng ký, thiếu ảnh, thiếu PIN, bị khóa; cảnh báo ảnh trùng và vai trò không có ai ký được | Tổng bốn nhóm bằng số nhân viên phải ký | Yêu cầu học viên |
| YC-KY-01.4 | Khóa chữ ký khi nghỉ việc; phiếu đã ký giữ nguyên | Người bị khóa không ký mới được | N9: QT.28 mục 6.3 |

### CN-KY-02 Ký và trình ký
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-KY-02.1 | Ký bằng tài khoản và mã PIN; lưu người ký, vai trò, giờ máy chủ, mã băm nội dung phiếu | Đổi một ký tự trong nội dung thì báo chữ ký không còn khớp | N9: QT.28 mục 6.1; Đề xuất |
| YC-KY-02.2 | Ký đúng vai trò (KY-01) và đúng thứ tự (KY-02) | Ký sai bị chặn, nêu người phải ký trước | N9: QT.24, 27, 28 |
| YC-KY-02.3 | Ký xong bước này tự trình bước sau; hộp chờ ký hiện phiếu, người trình, giờ trình, thời gian chờ | Người ký tiếp theo thấy phiếu ngay | Yêu cầu học viên |
| YC-KY-02.4 | Từ chối ký phải ghi lý do, phiếu về người lập | Người lập thấy lý do | Đề xuất |
| YC-KY-02.5 | Phiếu đã ký thì khóa (KY-03); phiếu chưa đủ chữ ký không in bản chính thức | Bản in có chữ "Chưa đủ chữ ký" | N9: QT.28 mục 5.1 |
| YC-KY-02.6 | Màn hình và bản in ghi "Chữ ký mô phỏng, không có giá trị pháp lý" | Có ở cả hai nơi | Đề xuất |

### CN-KY-03 Hủy ký và nhật ký
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-KY-03.1 | Chỉ người đã ký được hủy, phải có lý do; các bước ký sau mất hiệu lực và phải ký lại | Nhật ký còn đủ chữ ký cũ | N9: QT.28 mục 6.5.2 |
| YC-KY-03.2 | Không hủy khi thuốc đã phát, xét nghiệm đã có kết quả (KY-04); cho lập phiếu cập nhật ký riêng | Bị chặn, có nút lập phiếu cập nhật | N9: QT.28 mục 6.1.3 |
| YC-KY-03.3 | Nhật ký ký, hủy, khóa, mở khóa không sửa, không xóa được từ giao diện | Không có nút sửa, xóa | N9: QT.28 mục 6.1.4 |

### CN-KB-06 Đơn thuốc đủ chuẩn
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-KB-06.1 | Có ô số định danh người bệnh ở đăng ký; đơn thuốc in số này nếu có. Để trống thì nhắc ghi lý do, vẫn cho lưu | Đơn thuốc hiện số định danh khi có | N8: TT 26/2025, Điều 6, Khoản 2 ("nếu có"); phần nhắc lý do là đề xuất |
| YC-KB-06.2 | Trẻ dưới 72 tháng tuổi phải có họ tên người đưa đi khám | Thiếu thì báo lỗi | N8: TT 26/2025, Điều 6, Khoản 4 |
| YC-KB-06.3 | Bác sĩ ký đơn thì đơn có mã và trạng thái gửi mô phỏng: chờ gửi, đã gửi, lỗi, gửi lại | Mô phỏng được lỗi gửi và gửi lại | N8: TT 26/2025, Điều 12, Khoản 6 |
| YC-KB-06.4 | Xem và in đơn thuốc, bảng kê chi phí | In được hai mẫu | N1 |

## Đợt 3: bệnh án và tổng hợp hồ sơ

### CN-BA-01 Lập bệnh án ngoại trú
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-BA-01.1 | Chỉ lập cho người điều trị ngoại trú, ví dụ tăng huyết áp, đái tháo đường; một bệnh án gồm nhiều lần tái khám | Lượt khám thường không bị đòi bệnh án | Đề xuất |
| YC-BA-01.2 | Tự lấy hành chính, sinh hiệu, chẩn đoán, kết quả đã ký, đơn thuốc | Không phải nhập lại dữ liệu đã có | N5, Đề xuất |
| YC-BA-01.3 | Các mục nội dung theo mẫu bệnh án ngoại trú của Bộ Y tế | [cần bổ sung: mẫu trong TT 32/2023/TT-BYT] | [cần bổ sung] |

### CN-BA-04 Tổng hợp hồ sơ
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-BA-04.1 | Hiện số phiếu đã ký đủ, ký một phần, chưa ký; số chữ ký đã có trên số cần | Khớp cách đếm ở QT-KS-4.1 | Yêu cầu học viên |
| YC-BA-04.2 | Mỗi phiếu hiện thứ tự ký, người trình, người ký tiếp theo, đã chờ bao lâu | Mọi phiếu chưa đủ đều có người ký tiếp theo | Yêu cầu học viên |
| YC-BA-04.3 | Lọc hồ sơ theo người đang giữ, hồ sơ quá hạn | Lọc được | N9: QT.25 mục 6.2 |

### CN-BA-02 Hoàn tất, khóa và mở lại
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-BA-02.1 | Chỉ hoàn tất khi đủ phiếu, đủ chữ ký, có chẩn đoán chính và xử trí (HB-01) | Báo đúng phiếu, đúng người còn thiếu | N9: QT.25 mục 6.1.3 |
| YC-BA-02.2 | Hoàn tất thì khóa (HB-02); mở lại phải có lý do và người duyệt, giữ bản cũ là 1.0, bản sửa là 1.1 | Xem lại được mọi phiên bản | N9: QT.34 mục 6.2 |
| YC-BA-02.3 | Đã tạo XML mà mở lại hồ sơ thì XML cũ bị đánh dấu hết giá trị | Không dùng nhầm file cũ | N9: QT.34 mục 6.1.5 |

## Đợt 4: kiểm tra và xuất XML

Danh mục trường: `docs/bo_tai_lieu/truong_xml.csv`, cột `mini_his` là `co` thì phải làm.

### CN-XB-01 Kiểm tra hồ sơ và xuất XML mô phỏng
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-XB-01.1 | Kiểm tra năm lớp: chữ ký, hành chính và thẻ, thời gian, chuyên môn, tiền | Mỗi lỗi nêu bảng, trường, giá trị, cách sửa, căn cứ | Yêu cầu học viên, N10 |
| YC-XB-01.2 | Chặn khi hồ sơ chưa đủ chữ ký (XM-07) hoặc bảng kê chưa chốt (XM-01) | Bị chặn đúng mã | N9: QT.25 mục 6.4.5 |
| YC-XB-01.3 | Tạo Bảng 1 đến Bảng 4 với các trường có `mini_his` là `co` | Đủ trường, đúng kiểu, đúng độ dài theo bảng | N10 |
| YC-XB-01.4 | Quy tắc đọc từ `truong_xml.csv`; có quyết định mới thì sửa bảng, không sửa mã nguồn | Đổi độ dài một trường trong bảng thì kết quả kiểm tra đổi theo | Đề xuất |
| YC-XB-01.5 | File xuất ghi rõ là dữ liệu mô phỏng; không gửi cổng BHXH, không ký số XML | Có ghi chú trong file và trên màn hình | Đề xuất |

## Đợt 5: dược và báo cáo

### CN-DU-01 Nhập kho
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-DU-01.1 | Phiếu nhập: nguồn, số và ngày hóa đơn, ngày nhập, thuốc, số lô, hạn dùng, số lượng, giá | Tồn tăng đúng lô | N3, N6 |
| YC-DU-01.2 | Không xóa phiếu nhập khi thuốc trong phiếu đã xuất (KH-04) | Bị chặn | N3 |

### CN-DU-02 Cấp phát theo đơn
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-DU-02.1 | Hàng đợi các đơn tại quầy đã ký và đã thu tiền; thiếu một trong hai thì không phát được (KH-03) | Bị chặn | N3, N6 |
| YC-DU-02.2 | Tự chọn lô hết hạn sớm nhất, không dùng lô hết hạn (KH-02), không phát quá tồn (KH-01) | Trừ đúng lô, tách nhiều lô khi cần | N6, Đề xuất |
| YC-DU-02.3 | Hủy phát trả thuốc về đúng lô đã trừ | Tồn trở lại như trước khi phát | N3 |

### CN-XB-02 Báo cáo hoạt động
| Mã | Yêu cầu | Coi là xong khi | Nguồn |
|---|---|---|---|
| YC-XB-02.1 | Bốn báo cáo: số lượt khám, sổ khám bệnh, thu tiền theo dịch vụ, lỗi bảng kê theo mã; chọn khoảng ngày, xuất CSV | Tổng tiền bằng tổng các phiếu thu chưa hủy | N1, N3, Đề xuất |


CN-DU-03 (tồn kho, thẻ kho) chuyển sang để sau.

## Quy tắc mới cần thêm vào `minihis/rules.py`

| Mã | Khi nào báo | Căn cứ |
|---|---|---|
| KQ-01 | Xem kết quả chưa duyệt | Quy tắc phần mềm |
| KQ-02 | Kết thúc khám khi còn dịch vụ chưa có kết quả | Quy tắc phần mềm |
| KQ-03 | Thực hiện dịch vụ chưa thu tiền (đối tượng Dịch vụ) | Quy tắc phần mềm |
| KQ-04 | Người nhập tự duyệt kết quả | Quy tắc phần mềm |
| KY-01 | Ký sai vai trò | Quy tắc phần mềm, theo `quy_trinh_ky.csv` |
| KY-02 | Ký khi bước trước chưa ký | Quy tắc phần mềm, theo `quy_trinh_ky.csv` |
| KY-03 | Sửa phiếu đã ký | Quy tắc phần mềm |
| KY-04 | Hủy ký phiếu đã thực hiện | Quy tắc phần mềm |
| KY-05 | Nhân viên chưa có ảnh chữ ký, chưa đặt PIN hoặc bị khóa | Quy tắc phần mềm |
| XM-01 | Xuất XML khi bảng kê chưa chốt | Quy tắc phần mềm |
| XM-02 | Thiếu trường bắt buộc | QĐ 3556, bảng và trường tương ứng |
| XM-03 | Sai kiểu, sai định dạng ngày hoặc vượt độ dài | QĐ 3556, bảng và trường tương ứng |
| XM-04 | Tổng tiền không khớp giữa Bảng 1 và Bảng 2, 3 | QĐ 3556, Bảng 1, T_TONGCHI_BH |
| XM-05 | Mốc thời gian không hợp lý | QĐ 3556, Bảng 3, NGAY_YL; quan hệ trước sau là đề xuất |
| XM-06 | Thiếu hoặc sai mã người hành nghề | QĐ 3556, Bảng 3, MA_BAC_SI |
| XM-07 | Hồ sơ chưa đủ chữ ký | Quy tắc phần mềm |
| XM-08 | Chẩn đoán nghi ngờ nằm ở bệnh kèm theo, hoặc quá 12 mã | QĐ 3556, Bảng 1, MA_BENH_KT |
| XM-09 | Dịch vụ cận lâm sàng không có kết quả | QĐ 3556, Bảng 4 |
| HB-01 | Hoàn tất hồ sơ khi còn thiếu | Quy tắc phần mềm |
| HB-02 | Sửa hồ sơ đã khóa | Quy tắc phần mềm |
| KH-01 | Phát quá số tồn | Quy tắc phần mềm |
| KH-02 | Dùng lô đã hết hạn | Quy tắc phần mềm |
| KH-03 | Phát khi chưa thu tiền | Quy tắc phần mềm |
| KH-04 | Xóa phiếu nhập đã có thuốc xuất | Quy tắc phần mềm |

## Yêu cầu chung

| Mã | Yêu cầu | Nguồn |
|---|---|---|
| YC-CH-1 | Chạy trên một máy, không cần Internet sau khi cài | NGUYEN_TAC P1 |
| YC-CH-2 | Dữ liệu tổng hợp, có thể sinh lại; dải số CCCD, thẻ, điện thoại không trùng người thật | NGUYEN_TAC P2 |
| YC-CH-3 | Hiển thị được ở độ phân giải 1024×768 trở lên trên Chrome và Firefox | N3 |
| YC-CH-4 | Thời gian phản hồi của trợ lý với model thật: [cần bổ sung sau khi đo trên MacBook] | Đề xuất |
| YC-CH-5 | Mỗi thông báo lỗi có mã, cách sửa, căn cứ, và một quy trình trong HDSD | Đề xuất |
