# ADR-0001: Kiến trúc trợ lý RAG cục bộ và môi trường kiểm định

**Trạng thái:** Đề xuất (AI đề xuất, cần học viên và GVHD duyệt)
**Ngày:** 22/12/2026
**Người quyết định:** Học viên; GVHD [cần bổ sung tên]

## Bối cảnh

Một học viên phải xây trợ lý tra cứu hai nguồn tri thức (HDSD phần mềm và văn bản Bộ Y tế – BHYT), chạy hoàn toàn cục bộ, rồi đo được bằng bộ câu hỏi chuẩn và thử nghiệm khả dụng.

Dữ kiện đã kiểm:
- Kho tri thức hiện có 870 đoạn: 21 đoạn HDSD Mini-HIS (58 quy trình) và 849 đoạn từ 11 văn bản.
- Máy phát triển là MacBook Air M5, 24 GB RAM. Mỗi lần chạy có một người dùng.
- NGUYEN_TAC bắt buộc: Ollama, BM25 + embedding, cross-encoder, lọc hiệu lực trước khi xếp hạng lại, không trích dẫn thì không trả lời.

Giả định: đủ 15–20 văn bản và 7 bộ HDSD thật thì kho vẫn dưới khoảng 10.000 đoạn.

## Quyết định

Chọn phương án B: **một tiến trình FastAPI, chỉ mục nằm trong bộ nhớ, không cần máy chủ CSDL**.

```
Trình duyệt ── Mini-HIS (/his/…) có nút "Hỏi trợ lý" · trang riêng /tro-ly
      │  /api/ask
      ▼
Che thông tin cá nhân → định tuyến (thao tác / BHYT / lai / không rõ)
      → LỌC HIỆU LỰC theo ngày tra cứu → BM25 + vector → RRF → cross-encoder
      → câu lai: đi theo dòng "Căn cứ" của quy trình để lấy đúng điều khoản
      → dưới ngưỡng, hoặc chỉ có văn bản cũ mà thiếu bản thay thế: TỪ CHỐI
      → LLM qua Ollama, chỉ được ghi mã nguồn [A1], [B1] (ADR-0002)
      → kiểm tra mã nguồn, số hiệu văn bản, con số → gắn nhãn trích dẫn, cảnh báo
```

| Dữ liệu | Nơi lưu |
|---|---|
| Đoạn văn bản và metadata hiệu lực | `data/processed/<profile>/chunks.jsonl`, sinh lại được, có mã băm `kb_version` |
| Sổ đăng ký văn bản | `data/registry/nguon.csv` (ADR-0007), sửa trên trang `/nguon` hoặc Excel |
| Nhật ký hỏi đáp (đã che thông tin cá nhân) | SQLite `data/runtime/log.sqlite`, tự xóa sau 90 ngày |
| Mini-HIS | SQLite `data/runtime/minihis.sqlite` |
| Kho C | `data/benchmark/`, không bao giờ vào chỉ mục |

## Các phương án

### Phương án A: PostgreSQL + pgvector, chạy bằng Docker (SPEC 0.2)
| Tiêu chí | Đánh giá |
|---|---|
| Độ phức tạp | Cao: 3–4 container, migration, Ollama phải chạy ngoài Docker trên Mac |
| Chi phí | Tốn thêm RAM, trong khi LLM, embedding và reranker cùng chạy trên 24 GB |
| Khả năng mở rộng | Cao: nhiều người dùng, hàng triệu vector |
| Mức quen thuộc | Trung bình |

**Ưu:** gần với hệ thống vận hành thật; lọc hiệu lực bằng SQL. **Nhược:** hạ tầng nhiều hơn phần nghiên cứu; khó chạy lại trên máy người chấm.

### Phương án B: Một tiến trình, NumPy + BM25 + SQLite (chọn)
| Tiêu chí | Đánh giá |
|---|---|
| Độ phức tạp | Thấp: `make setup`, `make run` |
| Chi phí | Không thêm dịch vụ |
| Khả năng mở rộng | Thấp: hợp với một máy, vài người dùng, dưới khoảng 50.000 đoạn (ước lượng, chưa đo) |
| Mức quen thuộc | Cao: Python thuần |

**Ưu:** tìm vector chính xác, không có sai số của chỉ mục gần đúng nên kết quả lặp lại được; kiểm thử tự động toàn bộ luồng. **Nhược:** không chịu được nhiều người dùng đồng thời; phải nạp lại khi kho đổi.

### Phương án C: Nền tảng RAG có sẵn (ví dụ Dify, RAGFlow)
| Tiêu chí | Đánh giá |
|---|---|
| Độ phức tạp | Thấp lúc đầu, cao khi phải sửa sâu |
| Chi phí | Trung bình |
| Khả năng mở rộng | Trung bình |
| Mức quen thuộc | [cần bổ sung] |

**Ưu:** có giao diện nhanh. **Nhược:** khó chèn lọc hiệu lực trước khi xếp hạng, bước đi theo căn cứ và lớp kiểm tra số hiệu; khó tách từng thành phần để đo.

## Phân tích đánh đổi

Đóng góp của đề án nằm ở lọc hiệu lực, kết hợp hai kho và cơ chế từ chối. Phương án B để phần lớn mã nguồn nằm đúng ở các chỗ đó và cho phép bật tắt từng thành phần khi đo. Cái mất là khả năng phục vụ nhiều người, thứ mà đề án không đo.

## Hệ quả

- **Dễ hơn:** chạy lại trên máy khác, phân rã thành phần, kiểm thử.
- **Khó hơn:** triển khai cho cả bệnh viện. Khi đó thay lớp `Index` bằng pgvector, các phần khác giữ nguyên.
- **Xem lại khi:** kho vượt khoảng 50.000 đoạn, có trên 10 người hỏi đồng thời, hoặc cần phân quyền theo tài liệu.

## Phản biện quyết định và đề tài

### Ba câu khẳng định trong yêu cầu cần viết lại
| Câu gốc | Vấn đề | Câu đề nghị |
|---|---|---|
| "Công trình ứng dụng đầu tiên tích hợp hai nguồn tri thức" | Không chứng minh được bằng tìm kiếm hữu hạn | "Trong phạm vi tài liệu đã rà soát [cần bổ sung phạm vi], chưa thấy công trình nào tích hợp…" |
| "Ngăn chặn triệt để" trích dẫn quy định đã bị thay thế | Sai về kỹ thuật. Bảng chỉ tiêu QĐ 130 vẫn đang dùng nhưng bên trong dẫn tới TT 56/2017, TT 18/2022, TT 46/2016, đều hết hiệu lực từ 01/07/2025 (TT 25/2025, Điều 29) | "Loại văn bản hết hiệu lực khỏi truy xuất và cảnh báo khi đoạn còn hiệu lực dẫn chiếu văn bản cũ" |
| "Tuân thủ 100% quy định an toàn thông tin" | Chạy cục bộ chỉ giải quyết việc gửi dữ liệu ra ngoài. Chưa có phân quyền, mã hóa ổ đĩa, đánh giá cấp độ | "Không gửi dữ liệu ra dịch vụ bên ngoài trong quá trình vận hành" |

### Red team: cách làm hệ thống trả lời sai
1. **Sổ đăng ký sai thì câu trả lời sai mà vẫn trông đúng.** Lọc hiệu lực chỉ tốt bằng ngày tháng trong sổ. Hiện chưa văn bản nào được người thật kiểm tra chéo.
2. **Căn cứ đúng vị trí nhưng không đủ sức nặng.** Với BK-03, QĐ 130 chỉ quy định cách *ghi* trường `GT_THE_DEN`. Lý do không được thanh toán nằm ở Luật BHYT và NĐ 188/2025, hai văn bản chưa có trong kho.
3. **Bước đi theo căn cứ có tính vòng tròn.** Dòng "Căn cứ" trong HDSD Mini-HIS do chính dự án viết. HDSD thật không có sẵn dòng này, nên mức cải thiện trên câu hỏi lai có thể mất khi chuyển sang tài liệu bệnh viện.
4. **Lớp kiểm tra số chỉ bắt con số lạ.** Nó không bắt được câu diễn giải ngược nghĩa mà dùng đúng con số.
5. **Bộ lọc thông tin cá nhân dùng luật**, sẽ sót họ tên viết thường hoặc họ hiếm.

### Premortem: đề án thất bại vì sao
| Viễn cảnh | Nguyên nhân gốc | Phòng ngừa |
|---|---|---|
| Hội đồng bác phần kết quả | Câu hỏi, HDSD và quy tắc cùng một người (hoặc AI) viết | Hai người ngoài viết câu hỏi từ tình huống thật; tập test khóa trước khi chỉnh |
| Trợ lý trả lời sai quy định khi demo | Kho thiếu TT 13/2025, NĐ 188/2025, TT 01/2025 | Tải đủ văn bản trước, kiểm tra chéo sổ |
| Máy chạy quá chậm | LLM 9B, embedding, reranker cùng trên máy không quạt | Đo độ trễ sớm trên MacBook; nếu chậm, giảm `rerank.candidates` hoặc đổi model nhỏ |
| Hết thời gian vì làm HIS | Mini-HIS bị mở rộng dần | Khóa 12 màn hình, không thêm |

## Việc cần làm
1. [ ] Học viên duyệt ADR này.
2. [ ] Tải các văn bản ghi "CẦN TẢI" trong sổ, điền URL chính thống và người kiểm tra.
3. [ ] Chạy cấu hình chính thức trên MacBook, đo độ trễ và RAM.
4. [ ] Hiệu chỉnh ngưỡng với model thật, ghi vào cấu hình.
5. [ ] Hai người viết và duyệt Kho C.
