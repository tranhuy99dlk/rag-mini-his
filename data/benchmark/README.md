# Kho C – bộ câu hỏi chuẩn (BẢN NHÁP)

- Toàn bộ câu hỏi trong thư mục này do AI soạn nháp (`nguoi_bien_soan: "AI-nháp"`), chưa ai duyệt. Chỉ dùng để thử luồng và chỉnh tham số.
- Người soạn nháp cũng là người viết HDSD-SIM, nên câu hỏi gần với tài liệu hơn câu hỏi thật. Điểm đo trên bộ này cao hơn thực tế.
- Kho C không bao giờ được nạp vào chỉ mục (NGUYEN_TAC). `make test` kiểm tra điều này.

Việc phải làm trước khi lấy số liệu cho đề án:
1. Hai người viết câu hỏi từ ticket đã khử định danh và từ tình huống thật, đủ 200–300 câu.
2. Người duyệt điền `nguoi_duyet`, `ngay_duyet`; câu chưa duyệt bị `--split test` loại ra.
3. Tách `test.jsonl` riêng, không mở trong lúc chỉnh tham số.

Nhãn nguồn (`gold_a`, `gold_b`): `QT-SIM-5.4`, `26/2025/TT-BYT|Điều 6|8`, `130/QĐ-BYT|Bảng 1|GT_THE_DEN`, `25/2025/TT-BYT|Phụ lục II, Mẫu số 07|`. Chỉ cần trúng một nhãn trong mỗi danh sách.
