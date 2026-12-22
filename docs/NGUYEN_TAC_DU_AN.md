# NGUYÊN TẮC THỰC HIỆN DỰ ÁN

**Đề tài:** Xây dựng và kiểm nghiệm trợ lý tri thức AI tiếng Việt (RAG) chạy cục bộ hỗ trợ vận hành quy trình HIS/EMR và tra cứu pháp quy y tế – BHYT trong giai đoạn chuyển đổi số tại cơ sở y tế

**Nguồn:** `Ban_thuyet_minh_de_cuong_chi_tiet.docx` (Đề án tốt nghiệp Thạc sĩ định hướng ứng dụng – Trường ĐH Kinh tế, ĐH Đà Nẵng)

> Tài liệu này là bộ quy tắc ràng buộc cho mọi công việc của dự án: thu thập dữ liệu, xây dựng hệ thống, viết prompt, đánh giá và viết báo cáo. Khi có xung đột giữa tiện lợi kỹ thuật và một nguyên tắc dưới đây, **nguyên tắc được ưu tiên**.

---

## 1. Mục tiêu và phạm vi

Hệ thống giải quyết **hai bài toán** trong **một** trợ lý RAG duy nhất:

1. **Vận hành HIS/EMR:** tra cứu tức thì thao tác phần mềm cho bác sĩ, điều dưỡng, dược sĩ, nhân viên tiếp đón trong giai đoạn go-live/hypercare → giảm ticket hỗ trợ CNTT.
2. **Pháp quy y tế – BHYT:** tra cứu chính xác quy định Bộ Y tế và Luật BHYT đang có hiệu lực → giảm rủi ro bị BHXH xuất toán.

**Ngoài phạm vi:**
- Không tư vấn chẩn đoán, điều trị hay bất kỳ quyết định chuyên môn lâm sàng nào.
- Không đưa ra quyết định kê khai BHYT thay cho bác sĩ/bộ phận giám định.
- Không xử lý, lưu trữ hay truy vấn dữ liệu người bệnh.

---

## 2. Nguyên tắc cốt lõi (bắt buộc, không có ngoại lệ)

| # | Nguyên tắc | Diễn giải |
|---|-----------|-----------|
| P1 | **Chạy cục bộ 100%** | Mọi thành phần (embedding, reranker, LLM, vector DB, giao diện) chạy trên hạ tầng nội bộ cơ sở y tế. Không gọi API cloud bên ngoài, kể cả khi phát triển với dữ liệu thật. LLM chạy qua **Ollama** (Qwen3.5-9B / Gemma 4). |
| P2 | **Không dữ liệu người bệnh** | Hệ thống chỉ nạp tài liệu HDSD và văn bản pháp lý công khai. Mọi câu hỏi lấy từ ticket phải được khử định danh 100% **trước** khi đưa vào bất kỳ kho/tập dữ liệu nào. |
| P3 | **Không trích dẫn = không trả lời** | Mọi câu trả lời phải dẫn nguồn: *mục/trang HDSD* (Kho A) hoặc *số văn bản + điều/khoản* (Kho B). Câu trả lời không có trích dẫn hợp lệ được coi là lỗi. |
| P4 | **Từ chối khi không chắc chắn** | Khi truy vấn nằm ngoài cơ sở tri thức hoặc điểm truy xuất/rerank dưới ngưỡng tin cậy, hệ thống phải phát câu từ chối chuẩn, **không suy đoán**. |
| P5 | **Chỉ dùng văn bản còn hiệu lực** | Văn bản BHYT hết hiệu lực/bị thay thế bị loại khỏi luồng truy xuất bằng bộ lọc metadata thời gian (Temporal Metadata Filtering). |
| P6 | **Minh bạch AI** | Giao diện luôn hiển thị cố định: *"Hệ thống đang tương tác là Trợ lý tri thức AI"*. Trợ lý là công cụ tra cứu, không thay thế quyết định chuyên môn. |
| P7 | **Miễn trừ trách nhiệm BHYT** | Mọi câu trả lời liên quan BHYT kèm cảnh báo miễn trừ (mẫu tại mục 6.3). |
| P8 | **Hướng "quản lý y tế", không chỉ "CNTT"** | Mọi kết quả phải quy về tác động vận hành y tế: giảm ticket, thời gian thao tác EMR, rủi ro xuất toán, SUS/UTAUT. Chỉ số kỹ thuật là phương tiện, không phải đích. |

---

## 3. Nguyên tắc dữ liệu

### 3.1. Kho Tri thức A – HDSD HIS/EMR
- **Nội dung:** 7 bộ tài liệu HDSD hệ thống HIS, hướng dẫn thao tác từng bước, bộ testcase kỹ thuật.
- **Nguồn:** tài liệu đào tạo nội bộ bệnh viện.
- **Tiền xử lý:**
  - Trích xuất văn bản và hình ảnh (ảnh chụp màn hình: giữ chú thích/caption, ghi nhận vị trí trang).
  - Chunking **300–500 từ**, ưu tiên cắt theo ranh giới mục/bước thao tác; không cắt giữa một chuỗi bước.
- **Metadata tối thiểu mỗi chunk:**
  `kho=A`, `ten_tai_lieu`, `phan_he/module`, `phien_ban_tai_lieu`, `muc`, `trang`, `vai_tro_nguoi_dung` (bác sĩ/điều dưỡng/dược/tiếp đón – nếu xác định được).

### 3.2. Kho Tri thức B – Pháp quy Y tế & BHYT
- **Nội dung:** 15–20 văn bản hiện hành, gồm QĐ 130/QĐ-BYT (sửa đổi), TT 13/2025/TT-BYT, TT 06/2026/TT-BYT, NĐ 356/2025/NĐ-CP và các hướng dẫn thanh toán/xuất toán BHYT.
- **Nguồn:** chỉ lấy từ Cổng thông tin Bộ Y tế / BHXH (nguồn chính thống). Lưu kèm URL/nguồn và ngày tải.
- **Tiền xử lý:** chunking theo cấu trúc pháp lý (Chương → Điều → Khoản → Điểm); mỗi chunk giữ đủ ngữ cảnh "Điều X, Khoản Y".
- **Metadata bắt buộc:**

  | Trường | Ví dụ |
  |--------|-------|
  | `so_van_ban` | `130/QĐ-BYT` |
  | `loai_van_ban` | Quyết định / Thông tư / Nghị định / Công văn |
  | `co_quan_ban_hanh` | Bộ Y tế |
  | `ngay_ky` | `YYYY-MM-DD` |
  | `ngay_hieu_luc` | `YYYY-MM-DD` |
  | `ngay_het_hieu_luc` | `YYYY-MM-DD` hoặc `null` |
  | `trang_thai_hieu_luc` | `con_hieu_luc` / `het_hieu_luc` / `het_hieu_luc_mot_phan` |
  | `bi_thay_the_boi` / `sua_doi_boi` | số văn bản liên quan |
  | `dieu`, `khoan`, `diem` | vị trí trong văn bản |

- Metadata hiệu lực phải được **kiểm tra chéo thủ công** trước khi đưa vào kho; mọi thay đổi trạng thái hiệu lực được ghi log.

### 3.3. Kho Tri thức C – Dataset đánh giá (Benchmark)
- **Quy mô:** 200–300 câu hỏi.
- **Nguồn:** buổi đào tạo, ticket hỗ trợ hypercare, câu hỏi do chuyên gia y tế biên soạn. Khi chưa đủ ticket thực tế (trước go-live) → dùng **baseline testcases** giả lập từ tình huống thao tác khó trong các đợt tập huấn.
- **Phân loại bắt buộc** mỗi câu vào 1 trong 3 nhóm: `thao_tac` (HIS/EMR), `bhyt` (pháp quy), `lai` (kết hợp cả hai).
- **Mỗi câu hỏi phải có:** câu trả lời chuẩn (gold answer), danh sách chunk đúng (gold chunks – để tính Recall@k, MRR), nguồn trích dẫn chuẩn, người biên soạn/duyệt.
- **Kho C tách biệt hoàn toàn khỏi Kho A/B** – không bao giờ được index vào vector DB của hệ thống.

### 3.4. Quy tắc khử định danh (de-identification)
Trước khi một ticket trở thành câu hỏi benchmark, loại bỏ/thay thế: họ tên, mã bệnh nhân, số BHYT, CCCD, số điện thoại, địa chỉ, ngày sinh, mã hồ sơ/bệnh án, tên nhân viên. Checklist khử định danh phải được người thứ hai rà soát. Dữ liệu thô chưa khử định danh **không được** lưu trong repo hay trên máy phát triển.

---

## 4. Nguyên tắc kiến trúc (Hybrid Retrieval RAG)

```
Câu hỏi ─► Định tuyến truy vấn (A / B / lai)
         ─► Truy xuất lai: BM25  +  Dense Embedding
         ─► Bộ lọc metadata hiệu lực (Kho B)
         ─► Cross-Encoder Reranker → Top-K
         ─► Kiểm tra ngưỡng tin cậy ──(dưới ngưỡng)──► Từ chối chuẩn
         ─► LLM cục bộ (Ollama) + Prompt guardrails
         ─► Câu trả lời + trích dẫn + disclaimer (nếu BHYT)
```

1. **Truy xuất lai là bắt buộc:** BM25 (chính xác với mã thuật ngữ, mã dịch vụ kỹ thuật, số văn bản) **kết hợp** embedding ngữ nghĩa tiếng Việt (`AITeamVN/Vietnamese_Embedding` hoặc `bge-m3`). Không dùng riêng một phương pháp trong cấu hình chính thức.
2. **Tiền xử lý tiếng Việt nhất quán** giữa lúc index và lúc truy vấn (chuẩn hóa Unicode NFC, tách từ cho BM25, giữ nguyên số hiệu văn bản như `130/QĐ-BYT`).
3. **Định tuyến truy vấn:** xác định câu hỏi thuộc Kho A, Kho B hay cần cả hai; câu hỏi lai phải truy xuất từ cả hai kho.
4. **Lọc hiệu lực trước khi rerank:** chunk Kho B có `trang_thai_hieu_luc = het_hieu_luc` hoặc `ngay_het_hieu_luc < ngày truy vấn` bị loại; khi nhiều văn bản cùng điều chỉnh một vấn đề, ưu tiên văn bản mới nhất còn hiệu lực.
5. **Reranker Cross-Encoder** tinh lọc Top-K; ngưỡng tin cậy được hiệu chỉnh trên tập dev (không phải tập test) và ghi trong file cấu hình.
6. **Mọi tham số có thể thay đổi** (model, k, ngưỡng, kích thước chunk, trọng số fusion) nằm trong file cấu hình, có phiên bản – không hard-code.

---

## 5. Lựa chọn công nghệ

| Thành phần | Lựa chọn theo thuyết minh | Ràng buộc |
|-----------|---------------------------|-----------|
| LLM | Qwen3.5-9B / Gemma 4 qua Ollama | Nguồn mở, chạy cục bộ, tiếng Việt tốt |
| Embedding | AITeamVN/Vietnamese_Embedding hoặc bge-m3 | Tải về và chạy offline |
| Sparse | BM25 | Có tách từ tiếng Việt |
| Reranker | Cross-Encoder | Chạy offline |
| Hạ tầng | Máy chủ nội bộ cơ sở y tế | Không kết nối dịch vụ cloud |

Thay đổi lựa chọn công nghệ phải ghi lý do và kết quả so sánh vào nhật ký quyết định (mục 10).

---

## 6. Nguyên tắc sinh câu trả lời & guardrails

### 6.1. Quy tắc prompt hệ thống
- Chỉ trả lời dựa trên ngữ cảnh truy xuất được; cấm dùng kiến thức riêng của mô hình để bổ sung quy định hoặc thao tác.
- Bắt buộc trích dẫn theo định dạng thống nhất:
  - Kho A: `[HDSD <tên tài liệu> – Mục <x>, tr. <y>]`
  - Kho B: `[<số văn bản> – Điều <x>, Khoản <y>]`
- Thao tác HIS/EMR trình bày dạng **các bước đánh số**.
- Câu hỏi lai: trình bày tách bạch phần *thao tác* và phần *căn cứ pháp lý*.
- Trả lời bằng tiếng Việt, ngắn gọn, đúng thuật ngữ trong tài liệu gốc.

### 6.2. Câu từ chối chuẩn
> "Tôi không biết. Tài liệu hiện có không có thông tin đủ rõ và đủ tin cậy để trả lời câu hỏi này. Vui lòng liên hệ bộ phận hỗ trợ CNTT hoặc bộ phận giám định BHYT."

(Đổi ngày 22/12/2026 theo yêu cầu của học viên: nội dung chưa rõ thì trợ lý trả lời là không biết.)

### 6.3. Disclaimer BHYT (đính kèm mọi câu trả lời liên quan BHYT)
> "Thông tin trích dẫn mang tính chất tham khảo quy trình. Quyết định kê khai chi phí BHYT và hồ sơ pháp lý cuối cùng thuộc thẩm quyền của y bác sĩ và bộ phận giám định y tế."

### 6.4. Giao diện
- Banner cố định: **"Hệ thống đang tương tác là Trợ lý tri thức AI"**.
- Hiển thị nguồn trích dẫn có thể mở/xem đoạn gốc.
- Có nút phản hồi (hữu ích / không hữu ích / sai) để thu thập dữ liệu đánh giá online.

---

## 7. Nguyên tắc đánh giá

### 7.1. Bốn nhóm chỉ số độc lập

| Nhóm | Chỉ số | Cách đo |
|------|--------|---------|
| 1. Truy xuất | Recall@3, Recall@5, MRR | So với gold chunks trong Kho C |
| 2. Chất lượng trả lời | Faithfulness, Answer Relevance, tỷ lệ trích dẫn đúng nguồn | Chấm đôi bởi 2 chuyên gia độc lập → hệ số **Cohen's Kappa** |
| 3. Tác động vận hành | Tỷ lệ giảm ticket CNTT, tỷ lệ người dùng tự giải quyết sự cố, thời gian tìm câu trả lời trung bình | So sánh trước/sau triển khai (online evaluation) |
| 4. Chấp nhận người dùng | Điểm SUS, khảo sát UTAUT | Bảng hỏi chuẩn hóa sau giai đoạn thử nghiệm |

### 7.2. Quy tắc thực nghiệm
- **Báo cáo theo từng nhóm câu hỏi** (thao tác / BHYT / lai), không chỉ số tổng.
- **Thí nghiệm loại bỏ (ablation)** để chứng minh đóng góp của từng thành phần, tối thiểu: BM25 → Dense → Hybrid → Hybrid + Reranker → Hybrid + Reranker + Lọc hiệu lực.
- Đo riêng **tỷ lệ trích dẫn văn bản hết hiệu lực** (kỳ vọng ≈ 0 khi bật bộ lọc) và **tỷ lệ từ chối đúng** với câu hỏi ngoài phạm vi.
- Chia Kho C thành dev/test; chỉ tinh chỉnh tham số trên dev, báo cáo kết quả cuối trên test.
- Cố định seed, phiên bản model, phiên bản kho tri thức cho mỗi lần chạy; lưu kết quả kèm cấu hình để tái lập được.
- Đo baseline vận hành (số ticket, thời gian xử lý) **trước** khi đưa trợ lý vào sử dụng.

---

## 8. Quy trình thực hiện theo khung DSR

| Bước DSR | Công việc chính | Sản phẩm đầu ra |
|----------|----------------|-----------------|
| 1. Xác định bài toán | Thu thập số liệu ticket, khảo sát nhu cầu, tổng quan tài liệu & khoảng trống nghiên cứu | Mô tả bài toán, số liệu baseline |
| 2. Phân tích yêu cầu | Xác định người dùng, loại câu hỏi, yêu cầu chức năng/phi chức năng (cục bộ, bảo mật, thời gian phản hồi) | Đặc tả yêu cầu |
| 3. Thiết kế & xây dựng | Xây Kho A, B (kèm metadata), pipeline Hybrid RAG, guardrails, giao diện | Hệ thống chạy được + Kho C |
| 4. Triển khai thực nghiệm | Đánh giá offline trên Kho C; thử nghiệm thực địa tại đơn vị | Log, phản hồi người dùng |
| 5. Đánh giá & đo tác động | Tính 4 nhóm chỉ số, ablation, SUS/UTAUT, so sánh trước/sau | Chương kết quả, khuyến nghị quản lý |

Không chuyển sang bước tiếp theo khi sản phẩm đầu ra của bước trước chưa được rà soát.

---

## 9. Kiểm soát rủi ro

| Rủi ro | Biện pháp bắt buộc |
|--------|--------------------|
| Hội đồng đánh giá là đề tài CNTT thuần | Mỗi chương kết quả phải gắn với chỉ số vận hành y tế (ticket, thời gian thao tác EMR, rủi ro xuất toán, SUS/UTAUT) – xem P8 |
| Hallucination | P3 + P4: bắt buộc trích dẫn, từ chối khi dưới ngưỡng; đo Faithfulness |
| Trả lời theo văn bản hết hiệu lực | P5: metadata hiệu lực + bộ lọc tự động; rà soát định kỳ danh mục văn bản |
| Thiếu ticket thực tế trước go-live | Dùng baseline testcases giả lập từ các đợt tập huấn; bổ sung ticket thật khi có |
| Rò rỉ dữ liệu | P1 + P2: không cloud, khử định danh 100%, không lưu PII trong log |

---

## 10. Quy ước kỹ thuật & quản lý dự án

- **Cấu trúc thư mục gợi ý:**
  ```
  data/raw/        # tài liệu gốc (không commit nếu là tài liệu nội bộ)
  data/processed/  # chunk + metadata
  data/benchmark/  # Kho C (đã khử định danh)
  src/ingest/      # trích xuất, chunking, gán metadata
  src/retrieval/   # BM25, dense, fusion, filter, rerank
  src/generation/  # prompt, guardrails, gọi Ollama
  src/eval/        # tính chỉ số, ablation
  app/             # giao diện
  configs/         # cấu hình có phiên bản
  docs/decisions/  # nhật ký quyết định
  ```
- **Log:** ghi câu hỏi, chunk truy xuất, điểm số, câu trả lời, phản hồi người dùng – **không** ghi định danh người dùng/người bệnh.
- **Phiên bản hóa kho tri thức:** mỗi lần thêm/sửa văn bản hoặc đổi trạng thái hiệu lực → tăng phiên bản kho và ghi changelog.
- **Nhật ký quyết định:** mọi thay đổi model, tham số, cách chunking ghi lại: ngày, lý do, kết quả so sánh.
- **Tài liệu nội bộ bệnh viện** (HDSD, ticket) không đưa lên repository công khai.

---

## 11. Checklist hoàn thành (Definition of Done)

- [ ] Toàn bộ hệ thống chạy offline trên máy chủ nội bộ, không có lời gọi mạng ra ngoài.
- [ ] Kho A đủ 7 bộ HDSD, chunk 300–500 từ, có metadata mục/trang.
- [ ] Kho B đủ 15–20 văn bản, metadata hiệu lực đã kiểm tra chéo.
- [ ] Kho C 200–300 câu, đủ 3 nhóm, có gold answer + gold chunks, đã khử định danh và rà soát.
- [ ] 100% câu trả lời có trích dẫn hoặc là câu từ chối chuẩn.
- [ ] Banner minh bạch AI và disclaimer BHYT hiển thị đúng.
- [ ] Đã chạy đủ ablation và báo cáo 4 nhóm chỉ số theo từng nhóm câu hỏi.
- [ ] Có hệ số Kappa cho chấm điểm chuyên gia.
- [ ] Có số liệu vận hành trước/sau và kết quả SUS, UTAUT.
- [ ] Kết quả được diễn giải theo góc độ quản lý y tế.
