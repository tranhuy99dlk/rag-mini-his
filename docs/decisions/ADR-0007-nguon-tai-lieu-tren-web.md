# ADR-0007: Quản lý nguồn tài liệu trên web, đọc tài liệu bất kỳ, không rõ thì không biết

**Trạng thái:** Đề xuất · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
Trợ lý phải đọc tài liệu của từng bệnh viện, nhập cả thư mục trên web, theo dõi hiệu lực, hạn dùng và quan hệ thay thế. Trước đây tài liệu đơn vị phải theo khuôn `QT-x.y`, danh sách nằm ở hai file CSV và phải chạy lệnh.

## Quyết định
1. Một sổ `data/registry/nguon.csv` thay hai sổ cũ. Trang `/nguon` đọc và ghi sổ này; vẫn mở được bằng Excel.
2. Phần mềm chỉ **gợi ý** thông tin đọc từ file. Người quản lý duyệt thì trợ lý mới dùng.
3. Quan hệ thay thế ghi ở văn bản mới. Ngày hết hiệu lực của văn bản cũ được suy ra lúc đọc sổ, không ghi đè, nên bỏ quan hệ thì trở lại như trước.
4. Tài liệu đơn vị cắt theo mục, 150–350 từ mỗi đoạn, khác mức 300–500 từ của NGUYEN_TAC 3.1. Lý do: trích đúng mục.
5. Trợ lý từ chối khi đúng dòng trả lời còn để trống, hoặc đoạn tìm được không chứa loại thông tin được hỏi (số tiền, thời hạn, tỷ lệ).

## Các phương án
| | Sổ CSV + trang web (chọn) | CSDL + trang quản trị | Theo dõi thư mục, tự nạp |
|---|---|---|---|
| Độ phức tạp | Thấp | Trung bình | Thấp |
| Kiểm soát nội dung | Phải duyệt | Phải duyệt | Không: file sai vào thẳng câu trả lời |
| Sửa ngoài phần mềm | Excel | Khó | Không có thông tin hiệu lực |
| Nhiều người sửa cùng lúc | Kém | Tốt | Không áp dụng |

## Đo thử (chế độ demo, câu hỏi AI soạn, không phải kết quả đề án)
Trên 22 quy trình EMR mẫu, 25 câu trong phạm vi và 20 câu phải trả lời không biết:

| | Trước khi sửa | Sau khi sửa |
|---|---|---|
| Nói không biết đúng | 12/20 | 18/20 |
| Từ chối nhầm câu trả lời được | 0% | 12% |
| Có đúng mục trong 5 kết quả đầu | 92% | 84% |

## Đánh đổi
Chặt hơn thì đỡ trả lời bậy, nhưng có câu trả lời được mà trợ lý vẫn nói không biết. Bộ câu hỏi này cũng đã dùng để chỉnh, nên con số thật có thể thấp hơn. Phải đo lại với model thật.

## Hệ quả
- Trang `/nguon` không có đăng nhập, chỉ nghe trên máy đang chạy. Muốn mở cho nhiều người trong mạng nội bộ thì phải thêm đăng nhập trước.
- PDF là ảnh quét thì không đọc được, phần mềm báo ngay lúc nhập. Chưa có nhận dạng chữ.
