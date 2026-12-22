# ĐẶC TẢ KỸ THUẬT VÀ KẾ HOẠCH CODE DỰ ÁN

**Đề tài:** Xây dựng và kiểm nghiệm trợ lý tri thức AI tiếng Việt (RAG) chạy cục bộ hỗ trợ vận hành quy trình HIS/EMR và tra cứu pháp quy y tế – BHYT trong giai đoạn chuyển đổi số tại cơ sở y tế

**Phạm vi code:** (A) Trợ lý RAG · (B) Mini-HIS, HIS phòng khám cơ bản chạy cục bộ (phạm vi theo Home&Clinic) làm môi trường kiểm định · (C) Bộ đánh giá · (D) HDSD Mini-HIS

**Phiên bản:** 0.6 – 22/12/2026 (0.6: nguồn tài liệu quản lý trên web, một sổ `data/registry/nguon.csv` thay `kho_b_registry.csv` và `tai_lieu.csv`, xem ADR-0007; 0.5: trợ lý và Mini-HIS tách rời qua API, thêm hai bộ tài liệu ký điện tử và kiểm tra XML, xem ADR-0005, ADR-0006; 0.4: đổi tên Mini-HIS, phạm vi chuyển sang `ho-so/`, một file `config.yaml`; 0.3: bỏ PostgreSQL/Docker, trích dẫn bằng mã nguồn, xem mục 0.1; 0.2: phạm vi Mini-HIS theo Home&Clinic; CSDL HIS AIO chỉ để tham khảo; kiểm định cục bộ là chính; Kho A hai profile) · **Dùng cùng:** `docs/NGUYEN_TAC_DU_AN.md` (ưu tiên cao hơn tài liệu này khi có xung đột), `Ban_thuyet_minh_de_cuong_chi_tiet.docx`

---

## 0. Cách dùng tài liệu

- **Người đọc:** học viên và agent lập trình (Claude Code). Agent đọc theo thứ tự `CLAUDE.md` → `docs/NGUYEN_TAC_DU_AN.md` → tài liệu này. Agent làm theo milestone ở mục 12. Chỉ sang milestone sau khi DoD của milestone trước đã đạt (khớp NGUYEN_TAC mục 8).
- **Thứ tự ưu tiên khi xung đột:** NGUYEN_TAC > tài liệu này > tiện lợi kỹ thuật.
- **Nhãn dùng trong tài liệu:**
  - **[Giả định]**: điều kiện được coi là đúng để thiết kế; sai thì phải sửa thiết kế.
  - **[cần xác minh]**: phải kiểm tra lúc cài đặt hoặc với người có thẩm quyền.
  - **[Đề xuất – cần kiểm chứng]**: lựa chọn kỹ thuật do AI đề xuất, chưa có trong thuyết minh hay NGUYEN_TAC. Muốn dùng thì ghi vào `docs/decisions/`.
  - **[cần bổ sung]**: thông tin còn thiếu.
- Các lựa chọn công nghệ đã nêu trong NGUYEN_TAC mục 5 (Ollama, Qwen3.5-9B/Gemma 4, AITeamVN/Vietnamese_Embedding hoặc bge-m3, BM25, Cross-Encoder) là ràng buộc. Mọi lựa chọn khác trong tài liệu này là [Đề xuất – cần kiểm chứng].


### 0.1. Thay đổi của bản 0.3 và 0.4

**Bản 0.4 (ADR-0004):**
- Phạm vi chức năng nằm ở `ho-so/01_PHAM_VI.md`. Mục 2, 9.1–9.3 và 12 dưới đây chỉ còn giá trị lịch sử. Mini-HIS được bổ sung cận lâm sàng, XML và báo cáo, bệnh án ngoại trú, dược.
- R7: tham số nằm trong một file `config.yaml`, thay cho `configs/*.yaml`.
- R12: học viên xác nhận ngày 22/12/2026 đã được phép dùng nội dung tài liệu Home&Clinic và HIS AIO. Vẫn viết lại bằng lời riêng, không commit file gốc, không nạp vào kho tri thức.

**Bản 0.3 (đã code):**

Phần nào bên dưới còn nói khác bảng này thì **bảng này đúng**.

| Mục | Bản 0.2 | Bản 0.3 | Quyết định |
|---|---|---|---|
| 4, 5, 8.3 | PostgreSQL + pgvector, 2 dịch vụ, Docker | Một tiến trình FastAPI; `chunks.jsonl` + BM25 + NumPy trong bộ nhớ; SQLite cho log và Mini-HIS | ADR-0001 |
| 5 | HTMX; `underthesea` | JS thuần; `pyvi` | ADR-0001 |
| 5 | Embedding mặc định AITeamVN | `bge-m3` qua Ollama; AITeamVN chạy được qua `provider: sentence_transformers`, chưa thử | ADR-0001 |
| 8.4, 8.5 | LLM chép nhãn trích dẫn | LLM ghi mã `[A1]`, phần mềm gắn nhãn, kiểm tra số hiệu và con số | ADR-0002 |
| 8.1, 8.2 | Nhãn Điều/Khoản | Thêm nhãn Bảng/chỉ tiêu và Phụ lục/Mẫu số; gộp đoạn 300–500 từ | ADR-0003 |
| 8.4 | Lọc hiệu lực | Thêm: tra theo ngày quá khứ; chuyển sang bản thay thế; từ chối khi thiếu bản thay thế; cảnh báo dẫn chiếu văn bản cũ | ADR-0001 |
| 8.4 | Quota mỗi kho cho câu lai | Thêm bước đi theo dòng "Căn cứ" của quy trình | ADR-0001 |
| 8.4 | – | Từ chối câu hỏi chuyên môn lâm sàng trước khi truy xuất | NGUYEN_TAC mục 1 |
| 9.4 | Danh sách bảng dự kiến | Schema thật ở `minihis/db.py` | – |
| 10.6 | 5 cấu hình | 6 cấu hình, khai báo trong `src/eval/offline.py` | – |
| 14 | Lệnh đề xuất | `Makefile`, xem `README.md` | – |

---

## 1. Giả định

| Mã | Giả định | Trạng thái |
|---|---|---|
| GĐ1 | Sản phẩm chính và đối tượng kiểm nghiệm của đề án là **trợ lý RAG**. Mini-HIS là **HIS cơ bản chạy cục bộ**, mục đích duy nhất là làm môi trường kiểm định trợ lý RAG. Mini-HIS không phải đóng góp chính, không thay thế HIS thật, không dùng cho khám chữa bệnh. | Học viên xác nhận 20/12/2026 |
| GĐ2 | **Phạm vi chức năng Mini-HIS lấy từ bộ tài liệu VNPT Home&Clinic** (thư mục `Home&Clinic`), theo mô hình phòng khám ngoại trú có khám BHYT: tiếp đón → khám → chỉ định → đơn thuốc → viện phí/BHYT → (dược). Chỉ lấy danh sách chức năng và luồng nghiệp vụ, không lấy thiết kế (mục 3, R12). | Học viên xác nhận 20/12/2026 |
| GĐ3 | CSDL HIS AIO thật (qua DataGrip/MCP) **chỉ dùng để tham khảo** khái niệm nghiệp vụ, chỉ đọc. Nó không phải nguồn phạm vi, cũng không phải nguồn dữ liệu. Engine nhiều khả năng là PostgreSQL, suy từ cú pháp `SELECT * FROM sp_...()` trong HDSD. | Học viên xác nhận 20/12/2026; engine [cần xác minh] bằng `SELECT version();` |
| GĐ4 | Môi trường phát triển và kiểm định: MacBook Air M5, 24 GB RAM, Docker, VS Code, Claude Code. **Ollama chạy native trên macOS**, vì Docker trên macOS không dùng được GPU Apple. Container gọi Ollama qua `host.docker.internal:11434`. | [Đề xuất – cần kiểm chứng] |
| GĐ5 | **Kiểm định chính chạy cục bộ** (offline trên Kho C và thử nghiệm khả dụng trên Mini-HIS). Thử nghiệm thực địa tại bệnh viện là tùy chọn và cần được cho phép. | [cần xác minh] với học viên và GVHD, vì thuyết minh có hứa đo tác động vận hành |
| GĐ6 | **Kho A có hai bộ (profile)**, cùng một bộ phân tích: `sim` là HDSD của chính Mini-HIS, học viên viết theo cùng khuôn với HDSD HIS-AIO-CLOUD, dùng cho kiểm định cục bộ; `bv` là 7 HDSD HIS-AIO-CLOUD v1.0, bản "Thao tác từng bước" và testcase, chỉ dùng khi thử thực địa. Tài liệu Home&Clinic (UM, SRS, URD…) **không** được nạp vào kho tri thức. | [Đề xuất – cần kiểm chứng]; quyền dùng HDSD HIS-AIO [cần xác minh] với DTMed |
| GĐ7 | Kho B lấy từ thư mục `VB` và các file zip văn bản trên máy học viên. Mỗi văn bản vẫn phải có URL nguồn chính thống và ngày tải (NGUYEN_TAC 3.2). Kho B dùng chung cho cả hai profile. | [cần xác minh] từng văn bản |
| GĐ8 | Toàn bộ code viết bằng Python 3.12 (RAG, Mini-HIS, đánh giá), để một người bảo trì được. | [Đề xuất – cần kiểm chứng] |
| GĐ9 | Mini-HIS chỉ dùng **dữ liệu tổng hợp**. Không nhập bản ghi nào từ CSDL HIS AIO, và không dùng dữ liệu trong testlog/testcase của Home&Clinic. | Ràng buộc |
| GĐ10 | Trong khuôn khổ đề án không tích hợp trực tiếp vào HIS-AIO-CLOUD thật (việc đó cần DTMed phê duyệt). Nếu có thực địa, trợ lý chạy dạng web độc lập trong mạng LAN bệnh viện. | [cần xác minh] với DTMed và BV |
| GĐ11 | Tag model trên Ollama và phiên bản thư viện được kiểm tra lúc cài. Tài liệu này không khẳng định tag cụ thể. | [cần xác minh] |

---

## 2. Phạm vi sản phẩm

### 2.1. Các khối code và sản phẩm

| Khối | Thư mục | Vai trò trong đề án | Ưu tiên |
|---|---|---|---|
| A. Trợ lý RAG | `src/`, `app/` | Sản phẩm chính, đối tượng kiểm nghiệm (DSR bước 3–4) | P0 |
| B. Mini-HIS | `minihis/` | HIS phòng khám cơ bản chạy cục bộ, phạm vi theo Home&Clinic. Dùng để: (1) có phần mềm thật để viết HDSD Mini-HIS và sinh câu hỏi thao tác có đáp án kiểm chứng được; (2) nhúng trợ lý theo ngữ cảnh màn hình; (3) thử nghiệm khả dụng có bấm giờ, gồm cả tình huống "gặp lỗi → hỏi trợ lý hay gửi yêu cầu hỗ trợ"; (4) demo khi bảo vệ | P0, **Mức 1 giới hạn 3 tuần** |
| D. HDSD Mini-HIS | `docs/hdsd_sim/` | Kho A profile `sim`: tài liệu hướng dẫn sử dụng Mini-HIS, cùng khuôn với HDSD HIS-AIO-CLOUD | P0 |
| C. Bộ đánh giá | `src/eval/`, `data/benchmark/` | Tạo bằng chứng cho chương kết quả (DSR bước 5) | P0 |

### 2.2. Ngoài phạm vi (bổ sung cho NGUYEN_TAC mục 1)

- Mini-HIS không có nội trú, không có chức năng thật về ký số, liên thông cổng giám định BHXH, đơn thuốc quốc gia, cổng Dược, LIS, PACS, hóa đơn điện tử, ngân hàng.
- Mini-HIS không làm các chức năng thương mại hoặc kênh phụ của Home&Clinic: đăng ký gói, dùng thử, thanh toán gói, chăm sóc khách hàng qua Zalo, xác thực hai lớp, khám hộ gia đình, mini PACS, báo cáo thống kê.
- Không sao chép mã nguồn, giao diện, thiết kế dữ liệu, câu chữ đặc tả hay HDSD của Home&Clinic hoặc HIS-AIO-CLOUD vào Mini-HIS.
- Mini-HIS không phản ánh cấu hình thật của bệnh viện nào. Các cờ và quy tắc mô phỏng là cờ chung.

---

## 3. Ràng buộc cứng cho mọi phiên code

| # | Ràng buộc |
|---|---|
| R1 | **CSDL HIS AIO thật: chỉ SELECT.** Cấm INSERT, UPDATE, DELETE, mọi DDL, `SELECT ... INTO`, bảng tạm, gọi hàm hoặc thủ tục có ghi dữ liệu. Không lưu kết quả truy vấn vào bất kỳ database nào. Đầu mỗi phiên chạy `SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;`. |
| R2 | Trên CSDL thật chỉ được truy vấn: `information_schema`, `pg_catalog`, `pg_stat_user_tables`, các phép đếm tổng hợp (`count(*)`, `count(distinct …)`), bảng cờ cấu hình và bảng danh mục không chứa dữ liệu cá nhân. **Cấm đọc dòng dữ liệu** của bảng người bệnh, nhân viên, hồ sơ, tài chính. Các bảng đã biết thuộc nhóm này (vd. `person`, `employee`, `employee_facility_mapping`, `bhvn_ct70`) chỉ được đọc tên cột. |
| R3 | Không đưa ra khỏi CSDL thật: dữ liệu dòng, chuỗi kết nối, mật khẩu. Kết quả khảo sát cấu trúc lưu ở `docs/private/` (gitignore) và không đưa vào báo cáo công khai. |
| R4 | **P1 – cục bộ 100%.** Lúc chạy không có lời gọi mạng ra ngoài. Model tải một lần lúc cài, sau đó chạy với `HF_HUB_OFFLINE=1` và `TRANSFORMERS_OFFLINE=1`. Giao diện không dùng CDN: JS và CSS để sẵn trong repo. |
| R5 | **P2 – không dữ liệu người bệnh** trong kho tri thức, log, fixture kiểm thử, ảnh chụp và commit. Câu hỏi người dùng đi qua bộ lọc PII trước khi ghi log (mục 8.8). |
| R6 | **P3/P4.** Câu trả lời không có trích dẫn hợp lệ thì trả câu từ chối chuẩn. Không viết nhánh dự phòng "trả lời không trích dẫn". |
| R7 | Mọi tham số nằm trong `configs/*.yaml` có số phiên bản. Không hard-code model, k, ngưỡng, kích thước chunk hay trọng số fusion. |
| R8 | Tài liệu nội bộ (HDSD, ticket, testcase) để trong `data/raw/`, không commit, không đưa lên repository công khai. |
| R9 | Chỉ sang milestone sau khi DoD milestone trước đạt. Mỗi thay đổi về model, tham số hay cách chunking ghi vào `docs/decisions/ADR-xxxx-*.md` (ngày, lý do, kết quả so sánh). |
| R10 | Mọi câu trả lời liên quan BHYT kèm disclaimer (NGUYEN_TAC 6.3). Giao diện luôn hiển thị banner minh bạch AI (6.4). |
| R11 | Khi chưa chắc về nghiệp vụ HIS hoặc nội dung quy định: dừng lại và hỏi học viên, không đoán. |
| R12 | **Tài liệu Home&Clinic là tài liệu nội bộ của VNPT.** Agent chỉ được mở `Home_Clinic_Functions_Full.xlsx` và `VNPT_HomeClilnic_DSChucnangtheogoi_v2.0.0.xlsx` để lập danh sách chức năng. Không sao chép thiết kế dữ liệu, kiến trúc, giao diện, câu chữ đặc tả hay HDSD vào repo, vào kho tri thức hoặc vào đề án. Không commit thư mục này. Mở file khác phải hỏi học viên (mục 9.2). |
| R13 | HDSD Mini-HIS phải khớp với Mini-HIS. Mọi thay đổi giao diện phải cập nhật HDSD Mini-HIS, chạy lại test so khớp và tăng `kb_version`. |

---

## 4. Kiến trúc tổng thể

> Sơ đồ dưới đây là bản 0.2. Kiến trúc đã code ở ADR-0001.

```
┌──────────── Mạng nội bộ (docker network "internal", không ra Internet) ────────────┐
│                                                                                    │
│  Trình duyệt người dùng                                                            │
│    ├── Mini-HIS UI (minihis-web :8100) ── nhúng widget, gửi screen_code ──┐          │
│    └── Trang trợ lý độc lập (rag-api :8000/ui) ──────────────────────────┤          │
│                                                                          ▼          │
│  minihis-web (FastAPI + Jinja2 + HTMX)        rag-api (FastAPI)                     │
│        │                                        ├── pii_scrub → normalize           │
│        ▼                                        ├── router (A | B | AB)             │
│  minihis-db (PostgreSQL, dữ liệu tổng hợp)      ├── BM25 (bm25s) + dense (pgvector) │
│                                                 ├── fusion RRF                      │
│                                                 ├── temporal filter (Kho B)         │
│                                                 ├── reranker (cross-encoder)        │
│                                                 ├── ngưỡng tin cậy → từ chối        │
│                                                 ├── LLM (Ollama) + prompt guardrail │
│                                                 └── kiểm tra trích dẫn + disclaimer │
│                                                        │                            │
│  rag-db (PostgreSQL + pgvector):                       ▼                            │
│  chunk, metadata hiệu lực, log ẩn danh,     ollama :11434                           │
│  phản hồi                                   (native trên Mac; container trên        │
│                                              máy chủ Linux)                         │
│                                                                                    │
│  eval CLI (chạy riêng, ngoài luồng phục vụ) ── đọc data/benchmark/ (Kho C)          │
│  Kho C KHÔNG BAO GIỜ được nạp vào rag-db hay chỉ mục BM25                          │
└────────────────────────────────────────────────────────────────────────────────────┘
```

**Profile kho tri thức.** Kho A được nạp theo `kb_profile`:
- `sim`: HDSD Mini-HIS + Kho B, dùng cho kiểm định cục bộ trên Mini-HIS (chính).
- `bv`: HDSD HIS-AIO-CLOUD + Kho B, chỉ dùng khi thử thực địa.

Mỗi lần đánh giá chỉ dùng một profile, và kết quả báo cáo tách theo profile.

---

## 5. Công nghệ

> Các dòng CSDL, HTMX, tách từ, embedding đã đổi, xem mục 0.1.

| Thành phần | Lựa chọn | Ghi chú |
|---|---|---|
| Ngôn ngữ, gói | Python 3.12, `uv` | [Đề xuất – cần kiểm chứng] |
| Web API | FastAPI + Uvicorn | |
| Giao diện Mini-HIS | Jinja2 + HTMX + CSS tĩnh (đặt trong `static/`) | Không làm SPA, để giảm khối lượng |
| CSDL | PostgreSQL 16 + pgvector | Một engine cho cả Mini-HIS và kho vector. Lọc hiệu lực bằng SQL `WHERE` |
| Truy xuất sparse | `bm25s` + tách từ `underthesea` (phương án thay thế: `pyvi`) | Giữ nguyên token số hiệu văn bản, mã QT, mã ICD (mục 7) |
| Truy xuất dense | `AITeamVN/Vietnamese_Embedding`; `BAAI/bge-m3` làm phương án so sánh | sentence-transformers; chạy MPS trên Mac, CPU trên máy chủ. Số chiều vector [cần xác minh] |
| Reranker | Cross-encoder đa ngữ, mặc định `BAAI/bge-reranker-v2-m3` | Chất lượng tiếng Việt phải đo trên tập dev. Reranker tiếng Việt của AITeamVN là tùy chọn [cần xác minh tồn tại và giấy phép] |
| LLM | Qwen3.5-9B hoặc Gemma 4 qua Ollama, lượng tử 4-bit | Tag [cần xác minh khi `ollama pull`]. Ghi digest model vào mỗi lần chạy |
| Trích xuất tài liệu | `python-docx` (docx); LibreOffice headless chuyển docx → pdf để lấy số trang; `pdfplumber` (pdf); `openpyxl` (xlsx) | Tránh thư viện giấy phép AGPL nếu định phân phối code [cần xác minh] |
| Dữ liệu tổng hợp | Faker (`vi_VN`) + bộ sinh theo luật, seed cố định | |
| Kiểm thử | `pytest`, `httpx`, `pytest-socket` (chặn mạng trong test); Playwright tùy chọn | |
| Thống kê | pandas, scikit-learn (`cohen_kappa_score`), scipy | |
| Đóng gói | Docker Compose | Khi chạy trên Mac, Ollama nằm ngoài compose |

---

## 6. Cấu trúc repository

```
de-an-rag/
├── CLAUDE.md
├── README.md
├── Makefile
├── docker-compose.yml
├── .env.example                  # không chứa mật khẩu thật
├── .gitignore                    # data/raw/, docs/private/, reports/*/raw, .env
├── configs/
│   ├── rag.default.yaml
│   ├── ablation/
│   │   ├── 01_bm25.yaml
│   │   ├── 02_dense.yaml
│   │   ├── 03_hybrid.yaml
│   │   ├── 04_hybrid_rerank.yaml
│   │   └── 05_full.yaml          # hybrid + rerank + lọc hiệu lực
│   └── minihis.yaml              # screen_map, cờ cấu hình mô phỏng
├── data/
│   ├── raw/                      # KHÔNG commit
│   │   ├── kho_a_bv/             # HDSD HIS-AIO-CLOUD (chỉ khi có quyền dùng)
│   │   └── kho_b/                # văn bản pháp quy gốc
│   ├── registry/
│   │   └── kho_b_registry.csv    # metadata hiệu lực, kiểm tra chéo thủ công
│   ├── processed/                # chunk JSONL + manifest có phiên bản
│   └── benchmark/                # Kho C: dev.jsonl, test.jsonl, ood.jsonl, expired_trap.jsonl
├── src/
│   ├── common/                   # config.py, text_norm.py, pii_scrub.py, logging.py
│   ├── ingest/                   # kho_a_docx.py, kho_a_pdf.py, kho_a_xlsx.py, kho_b_legal.py,
│   │                             # chunker.py, page_locator.py, manifest.py
│   ├── retrieval/                # bm25_index.py, dense_index.py, fusion.py, temporal_filter.py,
│   │                             # router.py, rerank.py, context_boost.py, pipeline.py
│   ├── generation/               # prompts/, ollama_client.py, citation.py, guardrails.py
│   ├── api/                      # main.py, schemas.py, routes_ask.py, routes_feedback.py, routes_source.py
│   └── eval/                     # anchors.py, metrics_retrieval.py, metrics_answer.py, run_offline.py,
│                                 # ablation.py, kappa.py, online_metrics.py, report.py
├── app/                          # widget chat (1 file JS) + trang trợ lý độc lập
├── minihis/
│   ├── app/                      # main.py, routers/, templates/, static/
│   ├── db/                       # schema.sql, seed/
│   ├── synth/                    # generate.py
│   └── tasks/                    # kịch bản thử nghiệm khả dụng (*.yaml)
├── tests/
├── docs/
│   ├── NGUYEN_TAC_DU_AN.md
│   ├── SPEC_CODE_DU_AN.md
│   ├── hdsd_sim/                 # Kho A profile "sim": nguồn markdown → docx → pdf
│   ├── decisions/                # ADR-0001-cong-nghe.md, ...
│   └── private/                  # KHÔNG commit: home_clinic_scope.md, his_aio_notes.md
└── reports/                      # mỗi lần chạy một thư mục: config, manifest, digest, kết quả
```

Lưu ý về NGUYEN_TAC 3.4: ticket thô chưa khử định danh **không được** lưu trên máy phát triển, kể cả trong `data/raw/`. Khử định danh làm tại nơi giữ ticket (theo quy trình có người thứ hai rà soát). Repo chỉ nhận bản đã khử.

---

## 7. Cấu hình mẫu (`configs/rag.default.yaml`)

```yaml
version: "0.2.0"
kb_profile: sim                   # sim (HDSD Mini-HIS, kiểm định cục bộ) | bv (HDSD HIS-AIO, thực địa)
kb_version: "Asim-0.1+B-0.1"

paths:
  processed: data/processed
  registry: data/registry/kho_b_registry.csv

text:
  unicode: NFC
  segmenter: underthesea          # hoặc pyvi
  protect_patterns:               # giữ nguyên thành 1 token khi tách từ
    - '\d{1,5}/\d{4}/[A-ZĐ]{1,4}-[A-ZĐ]{1,6}'   # 13/2025/TT-BYT, 356/2025/NĐ-CP
    - '\d{1,5}/[A-ZĐ]{1,4}-[A-ZĐ]{1,6}'          # 130/QĐ-BYT
    - 'QT-\d+(\.\d+)*'                            # mã quy trình HDSD
    - '[A-Z]\d{2}(\.\d{1,2})?'                    # mã ICD-10
  dash_normalize: true            # đổi -, ‒, —, − về "–" trước khi kiểm tra trích dẫn

chunking:
  min_words: 300
  max_words: 500
  overlap_words: 50
  never_split_inside: [step_list, legal_point, table_row]

retrieval:
  bm25:   {top_k: 30}
  dense:  {model: AITeamVN/Vietnamese_Embedding, top_k: 30}
  fusion: {method: rrf, k: 60, weights: {bm25: 1.0, dense: 1.0}}
  temporal_filter: {enabled: true, as_of: today}
  rerank: {enabled: true, model: BAAI/bge-reranker-v2-m3, top_k: 5, threshold: null}
  # threshold = null: BẮT BUỘC hiệu chỉnh trên dev trước khi chạy test; pipeline từ chối khởi động ở chế độ test nếu còn null

router:
  method: rules_then_both         # không chắc chắn → truy xuất cả hai kho

context_boost:
  enabled: false                  # chỉ bật ở biến thể thí nghiệm Mini-HIS
  factor: 1.2

generation:
  provider: ollama
  base_url: http://host.docker.internal:11434
  model: "<điền tag sau khi pull>"
  temperature: 0.1
  seed: 42
  num_ctx: 8192
  max_tokens: 700
  citation_retry: 1

guardrails:
  require_citation: true
  refuse_on_invalid_citation: true

logging:
  store_query_text: scrubbed       # chỉ lưu bản đã lọc PII
  retention_days: 90               # [cần bổ sung] theo quy định của BV
```

---

## 8. Khối A – Trợ lý RAG

### 8.1. Nạp Kho A (HDSD HIS/EMR)

**Đầu vào theo profile:**
- `sim` (chính): HDSD Mini-HIS (mục 9.7), xuất docx và PDF từ `docs/hdsd_sim/`.
- `bv` (thực địa, tùy chọn): 7 file docx HDSD HIS-AIO-CLOUD v1.0, PDF "Thao tác từng bước", testcase xlsx v0.1. Chỉ nạp bản đã viết lại theo HIS-AIO. Bộ 112 testcase mẫu viết theo sản phẩm khác **không** được nạp, vì sẽ sinh câu trả lời sai menu.
- Tài liệu Home&Clinic: **không** nạp ở profile nào (R12).

Hai profile cùng khuôn tài liệu, nên dùng chung một bộ phân tích. Trong metadata, `ten_tai_lieu` và `muc` (`QT-SIM-x.y` hoặc `QT-x.y`) cho biết chunk thuộc profile nào.

**Quy trình xử lý:**
1. Đọc cấu trúc heading của docx (style Heading 1–3). Phương án dự phòng: pandoc sang markdown.
2. Nhận diện khối quy trình theo tiêu đề `QT-x.y`. Mỗi quy trình trong HDSD có cấu trúc cố định: bảng thông tin (Mục đích, Vai trò, Menu, Điều kiện trước), Các bước thực hiện, Kết quả mong đợi, Lưu ý.
3. Tạo chunk:
   - Quy trình dài 300–500 từ: một quy trình là một chunk.
   - Quy trình ngắn hơn 300 từ: gộp với quy trình kề bên trong cùng mục cha, giữ danh sách mọi mã QT trong metadata.
   - Quy trình dài hơn 500 từ: cắt tại ranh giới giữa hai bước, không cắt giữa một bước. Đầu mỗi phần lặp lại tiêu đề và bảng thông tin.
4. **Số trang:** docx không có số trang cố định. Cách xử lý: chuyển docx sang PDF bằng LibreOffice headless (cùng phiên bản tài liệu), tìm trang chứa tiêu đề QT bằng pdfplumber, ghi vào `trang`. Không định vị được thì `trang = null`, trích dẫn dùng mục, và báo cáo tỷ lệ chunk thiếu trang.
5. **Dấu `[CẦN XÁC NHẬN]`** trong HDSD: gán `can_xac_nhan: true`. Câu trả lời dùng chunk này phải kèm câu: "Bước này trong HDSD đang chờ xác nhận."
6. **Ảnh:** HDSD v1.0 đã bỏ ảnh gốc vì ảnh có thông tin người bệnh, nên v0.1 không xử lý ảnh. Nếu sau này có ảnh: chỉ dùng chú thích, không OCR ảnh có dữ liệu người bệnh.
7. **Vai trò:** lấy từ ô "Vai trò" của bảng thông tin, chuẩn hóa về `{bac_si, dieu_duong, duoc, tiep_don, thu_ngan, ktv_cls, it, quan_tri, khac}`.

**Metadata mỗi chunk Kho A:**

```json
{
  "chunk_id": "A:<sha1(ten_tai_lieu|phien_ban|muc|part_idx)[:16]>",
  "kho": "A",
  "ten_tai_lieu": "HDSD HIS-AIO-CLOUD – Khám bệnh, điều trị và CLS",
  "phan_he": "kham_benh",
  "phien_ban_tai_lieu": "1.0",
  "muc": "QT-3.2",
  "qt_codes": ["QT-3.2"],
  "menu_path": "Khám chữa bệnh > Khám bệnh",
  "trang": 14,
  "vai_tro_nguoi_dung": ["bac_si"],
  "can_xac_nhan": false,
  "citation_label": "[HDSD Khám bệnh, điều trị và CLS – Mục QT-3.2, tr. 14]",
  "nguon_file_sha256": "…"
}
```

`citation_label` được dựng sẵn lúc nạp. LLM chỉ việc chép lại, nhờ vậy giảm lỗi trích dẫn (mục 8.5).

### 8.2. Nạp Kho B (pháp quy y tế – BHYT)

**Bước 1 – Sổ đăng ký văn bản (làm thủ công trước).** File `data/registry/kho_b_registry.csv` có các cột theo NGUYEN_TAC 3.2, thêm: `url_nguon`, `ngay_tai`, `file_sha256`, `nguoi_kiem_tra`, `ngay_kiem_tra`, `ghi_chu`. Giá trị `trang_thai_hieu_luc` mở rộng thêm `chua_hieu_luc` cho văn bản đã ban hành nhưng chưa đến ngày hiệu lực. Bộ nạp **từ chối** văn bản không có trong sổ, hoặc có dòng trong sổ nhưng chưa ghi người kiểm tra.

**Bước 2 – Phân tích cấu trúc pháp lý:**
- Thân văn bản: nhận diện `Chương [IVXLC]+`, `Điều \d+[a-z]?\.`, khoản (`^\d+\.`), điểm (`^[a-zđ]\)`). Mỗi chunk giữ đủ ngữ cảnh "Điều X, Khoản Y".
- **Phụ lục dạng bảng:** phần nội dung chính của QĐ 130/QĐ-BYT và các văn bản sửa đổi là các bảng chỉ tiêu dữ liệu XML trong phụ lục, không phải Điều/Khoản. Phải chunk theo bảng (mỗi bảng hoặc nhóm dòng chỉ tiêu là một chunk, không cắt giữa một dòng). Định dạng trích dẫn mở rộng: `[<số văn bản> – Phụ lục <x>, <bảng/mục>]`. Đây là phần mở rộng so với NGUYEN_TAC 6.1, phải ghi ADR. [Đề xuất – cần kiểm chứng]

**Bước 3 – Văn bản sửa đổi chồng lớp.** Ví dụ chuỗi QĐ 130 → QĐ 4750 → QĐ 3176, cả ba đều còn hiệu lực một phần.
- Ưu tiên văn bản hợp nhất chính thức (VBHN) nếu có [cần xác minh từng văn bản].
- Không có VBHN thì ghi hiệu lực ở **cấp chunk**: các trường `chunk_hieu_luc_tu`, `chunk_hieu_luc_den` và `bi_sua_doi_boi` ghi đè giá trị cấp văn bản cho điều/khoản đã bị thay thế.
- Khi cả bản cũ và bản sửa đổi cùng được truy xuất: ưu tiên bản mới, câu trả lời ghi chú "đã được sửa đổi bởi …".

**Logic lọc hiệu lực** (chạy **trước** rerank, NGUYEN_TAC 4.4):

```sql
WHERE kho = 'B'
  AND trang_thai_hieu_luc IN ('con_hieu_luc', 'het_hieu_luc_mot_phan')
  AND ngay_hieu_luc <= :as_of
  AND (ngay_het_hieu_luc IS NULL OR ngay_het_hieu_luc > :as_of)
  AND (chunk_hieu_luc_tu IS NULL OR chunk_hieu_luc_tu <= :as_of)
  AND (chunk_hieu_luc_den IS NULL OR chunk_hieu_luc_den > :as_of)
```

**Quyết định thiết kế về `as_of`:** mặc định là ngày truy vấn. Tuy vậy có những câu hỏi về hồ sơ của giai đoạn trước, chẳng hạn hồ sơ trước 01/07/2026 vẫn mã ICD theo chế độ cũ. Nếu luôn lọc theo hôm nay, hệ thống sẽ trả lời sai các câu đó. Vì vậy API cho phép truyền `as_of_date` tường minh; giao diện để ở mục "nâng cao"; log ghi lại. [Đề xuất – cần kiểm chứng]

### 8.3. Lập chỉ mục (rag-db)

> Đã đổi ở bản 0.3, xem mục 0.1 và ADR.

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE kb_chunk (
  chunk_id            text PRIMARY KEY,
  kho                 char(1) NOT NULL CHECK (kho IN ('A','B')),
  kb_version          text NOT NULL,
  content             text NOT NULL,
  content_bm25        text NOT NULL,          -- đã chuẩn hóa + tách từ
  citation_label      text NOT NULL,
  meta                jsonb NOT NULL,
  ngay_hieu_luc       date,
  ngay_het_hieu_luc   date,
  chunk_hieu_luc_tu   date,
  chunk_hieu_luc_den  date,
  trang_thai_hieu_luc text
);
CREATE INDEX ON kb_chunk (kho, trang_thai_hieu_luc, ngay_hieu_luc, ngay_het_hieu_luc);

-- Mỗi model embedding một bảng, vì cột vector có số chiều cố định
CREATE TABLE kb_emb_<model_slug> (
  chunk_id  text PRIMARY KEY REFERENCES kb_chunk(chunk_id) ON DELETE CASCADE,
  embedding vector(<dim>)                     -- dim theo model, [cần xác minh]
);
CREATE INDEX ON kb_emb_<model_slug> USING hnsw (embedding vector_cosine_ops);

CREATE TABLE qa_log (
  log_id          uuid PRIMARY KEY,
  created_at      timestamptz NOT NULL DEFAULT now(),
  session_id      text,                       -- ngẫu nhiên, không gắn danh tính
  dept_code       text,                       -- mã khoa giả danh do người dùng chọn, phục vụ đo theo khoa
  screen_code     text,
  query_scrubbed  text NOT NULL,
  pii_detected    boolean NOT NULL,
  route           text,
  as_of_date      date,
  retrieved       jsonb,                      -- chunk_id + điểm từng giai đoạn
  answer          text,
  refused         boolean NOT NULL,
  latency_ms      integer,
  config_version  text,
  kb_version      text,
  model_digest    text
);

CREATE TABLE feedback (
  log_id     uuid REFERENCES qa_log(log_id),
  rating     text CHECK (rating IN ('huu_ich','khong_huu_ich','sai')),
  comment_scrubbed text,
  created_at timestamptz NOT NULL DEFAULT now()
);
```

Chỉ mục BM25 lưu trên đĩa tại `data/processed/bm25/<kb_version>/`. Ứng viên BM25 của Kho B cũng phải qua lọc hiệu lực bằng cách giao với tập `chunk_id` hợp lệ từ SQL, trước khi rerank.

### 8.4. Luồng xử lý một câu hỏi

> Đã đổi ở bản 0.3, xem mục 0.1 và ADR.

```python
def answer(question, as_of=today(), screen_code=None, dept_code=None):
    q_clean, pii_found = pii_scrub(question)       # có PII: cảnh báo người dùng, chỉ xử lý bản đã che
    q_norm = normalize(q_clean)                     # NFC, chuẩn hóa dấu gạch, giữ token bảo vệ
    route = router(q_norm)                          # "A" | "B" | "AB"
    cands = hybrid_retrieve(q_norm, route)          # BM25 top30 + dense top30 cho từng kho → RRF
    cands = temporal_filter(cands, as_of)           # chỉ áp cho Kho B
    if cfg.context_boost.enabled and screen_code:
        cands = context_boost(cands, screen_code)   # chỉ Kho A; tắt trong ablation chính
    top = rerank(q_norm, cands)[:cfg.rerank.top_k]
    if not top or max_score(top) < cfg.rerank.threshold:
        return refusal()
    if route == "AB":
        parts = split_by_kho(top)                   # phần nào thiếu căn cứ → câu từ chối chuẩn cho phần đó
    draft = llm(build_prompt(q_clean, top, route))
    if draft.strip() == "<REFUSE>":
        return refusal()
    ok, citations = validate_citations(draft, top)
    if not ok and cfg.generation.citation_retry:
        draft = llm(build_prompt(q_clean, top, route, strict=True))
        ok, citations = validate_citations(draft, top)
    if not ok:
        return refusal()
    out = render(draft, citations)                  # [[...]] → [ ... ], đánh số bước
    if route in ("B", "AB") or any(c.kho == "B" for c in citations):
        out += BHYT_DISCLAIMER
    log(...)                                        # không ghi danh tính
    return out
```

**Bộ định tuyến (v0.1 theo luật; sau đó đo độ chính xác trên dev):**
- Tín hiệu Kho B: khớp mẫu số hiệu văn bản; các từ "BHYT", "bảo hiểm", "xuất toán", "giám định", "thanh toán BHYT", "thông tư", "nghị định", "quyết định", "điều", "khoản", "XML", "quy định".
- Tín hiệu Kho A: "cách", "làm sao", "thao tác", "màn hình", "nút", "menu", "không hiện", "báo lỗi", "in phiếu", "tick", "ký bệnh án".
- Có cả hai loại tín hiệu → `AB`. Không có tín hiệu nào → `AB` (an toàn).
- Phương án nâng cấp: bộ phân loại nhỏ trên embedding. Chỉ làm khi độ chính xác định tuyến trên dev dưới mục tiêu [cần bổ sung mục tiêu].

**Bộ kiểm tra trích dẫn:**
- Chuẩn hóa dấu gạch trước, rồi trích nhãn `[[...]]` trong bản nháp.
- Mỗi nhãn phải khớp **đúng** `citation_label` của một chunk trong `top`. Nhãn không khớp được coi là trích dẫn bịa: bản nháp không hợp lệ.
- Điều kiện hợp lệ: có ít nhất một nhãn hợp lệ và không có nhãn không hợp lệ.
- Độ phủ trích dẫn (tỷ lệ bước/nhận định có nhãn) không chặn ở runtime mà đo trong đánh giá.

### 8.5. Prompt hệ thống (v0.1)

> Đã đổi ở bản 0.3, xem mục 0.1 và ADR.

```
Bạn là "Trợ lý tri thức AI" hỗ trợ nhân viên y tế tra cứu thao tác phần mềm HIS/EMR
và quy định của Bộ Y tế, Bảo hiểm y tế.

QUY TẮC BẮT BUỘC
1. Chỉ dùng thông tin trong phần NGỮ CẢNH. Không dùng hiểu biết riêng để bổ sung
   quy định, con số, tên menu hay thao tác.
2. Cuối mỗi bước thao tác và mỗi nhận định pháp lý, chép NGUYÊN VĂN nhãn nguồn [[...]]
   của đoạn ngữ cảnh đã dùng. Không tự tạo nhãn mới.
3. Thao tác trình bày thành các bước đánh số; dùng đúng tên menu, nút, ô nhập như trong tài liệu.
4. Câu hỏi cần cả thao tác và căn cứ pháp lý: viết hai phần có tiêu đề
   "Thao tác trên phần mềm" và "Căn cứ pháp lý".
5. Nếu NGỮ CẢNH không đủ để trả lời, chỉ trả lời đúng một dòng: <REFUSE>
6. Không chẩn đoán, không tư vấn điều trị, không quyết định kê khai BHYT thay người dùng.
7. Trả lời bằng tiếng Việt, ngắn gọn.

NGỮ CẢNH
[[HDSD Khám bệnh, điều trị và CLS – Mục QT-3.2, tr. 14]]
<nội dung đoạn>

[[130/QĐ-BYT – Phụ lục 1, Bảng 1]]
<nội dung đoạn>

CÂU HỎI
<câu hỏi đã lọc PII>
```

**Câu từ chối chuẩn** (thay cho `<REFUSE>`) và **disclaimer BHYT**: dùng nguyên văn NGUYEN_TAC 6.2 và 6.3, để trong `src/generation/prompts/texts.py`, không sửa câu chữ.

### 8.6. API

| Phương thức | Đường dẫn | Đầu vào | Đầu ra |
|---|---|---|---|
| POST | `/api/ask` | `{question, as_of_date?, screen_code?, dept_code?, session_id?}` | `{answer_markdown, citations:[{chunk_id, label, kho}], refused, route, disclaimer, warnings[], latency_ms, log_id}` |
| POST | `/api/feedback` | `{log_id, rating, comment?}` | `{ok}` |
| GET | `/api/source/{chunk_id}` | – | `{content, meta}`, dùng cho trình xem đoạn gốc |
| GET | `/api/health` | – | `{config_version, kb_version, model_digests, db_ok}` |

- Không lưu danh tính người dùng. Ở thực địa, trợ lý chỉ mở trong mạng LAN bệnh viện. Xác thực cơ bản là tùy chọn [cần bổ sung theo yêu cầu của BV].
- `dept_code` là mã khoa giả danh do người dùng chọn một lần. Nó phục vụ thiết kế đo theo khoa ở mục 10.8, không định danh cá nhân.

### 8.7. Giao diện trợ lý

- Widget gồm một file JS thuần, nhúng được vào Mini-HIS và trang độc lập `/ui`.
- Banner cố định: **"Hệ thống đang tương tác là Trợ lý tri thức AI"**.
- Dòng nhắc cố định cạnh ô nhập: "Không nhập họ tên, mã bệnh nhân, số thẻ BHYT, CCCD của người bệnh."
- Hiển thị bước đánh số. Câu hỏi lai tách hai phần.
- Nhãn trích dẫn bấm được, mở cửa sổ xem đoạn gốc qua `/api/source`.
- Ba nút phản hồi: hữu ích / không hữu ích / sai.
- Trang `/ui` cho chọn mã khoa giả danh. `as_of_date` đặt trong mục nâng cao.

### 8.8. Lọc PII (câu hỏi và nhận xét)

- Mẫu regex tối thiểu: CCCD 12 số; CMND 9 số; mã thẻ BHYT dạng 2 chữ cái + 13 số; số điện thoại di động 10 số bắt đầu bằng 0; ngày tháng năm dạng ngày sinh; mã người bệnh, mã hồ sơ theo định dạng HIS-AIO [cần bổ sung định dạng]; chuỗi kiểu "bệnh nhân/BN + họ tên".
- Họ tên tiếng Việt khó bắt bằng regex: thêm heuristic (cụm 2–4 từ viết hoa có họ phổ biến) và NER là tùy chọn.
- **Đo recall** của bộ lọc trên một tập câu hỏi tổng hợp có chèn PII giả. Ngưỡng chấp nhận [cần bổ sung].
- Bản gốc của câu hỏi không bao giờ được ghi xuống đĩa. Chỉ lưu bản đã che và cờ `pii_detected`.

---

## 9. Khối B – Mini-HIS: HIS phòng khám cơ bản chạy cục bộ

### 9.1. Mục đích và giới hạn

- **Mục đích duy nhất:** làm môi trường kiểm định trợ lý RAG chạy cục bộ (bốn việc ở mục 2.1).
- **Mô hình nghiệp vụ:** phòng khám ngoại trú có khám BHYT. Phạm vi theo danh sách chức năng Home&Clinic gói cơ bản (bản 2.0), cộng phần BHYT bổ sung ở bản 2.1.
- **Banner trên mọi màn hình:** "HIS mô phỏng phục vụ nghiên cứu – không dùng cho khám chữa bệnh – dữ liệu giả lập".
- **"Cơ bản" nghĩa là** đủ luồng và quy tắc để sinh tình huống hỏi đáp. Cụ thể:
  - in ấn chỉ là xem trước HTML;
  - không làm báo cáo thống kê;
  - phân quyền chỉ gồm 4 vai trò: tiếp đón, bác sĩ, thu ngân, quản trị.
- **Thời gian:** Mức 1 giới hạn 3 tuần (milestone M2). Mức 2 chỉ làm khi các milestone đúng tiến độ.

### 9.2. Nguồn phạm vi và cách dùng tài liệu Home&Clinic

Tài liệu trong thư mục `Home&Clinic` là tài liệu nội bộ của VNPT. Bản URD có dấu theo dõi người tải trên từng trang. Danh sách chức năng của một phòng khám là kiến thức nghiệp vụ phổ biến, còn thiết kế chi tiết thì không. Vì vậy:

| Tài liệu | Được dùng để | Không được |
|---|---|---|
| `Home_Clinic_Functions_Full.xlsx`, `VNPT_HomeClilnic_DSChucnangtheogoi_v2.0.0.xlsx` | Lập danh sách chức năng (mục 9.3) | Chép mô tả nguyên văn vào repo |
| URD/SRS V2.1.0, phần BHYT (đăng ký khám BHYT, nghỉ hưởng BHXH, chuyển viện, kiểm tra bảng kê, tổng hợp dữ liệu theo QĐ 130) | Hiểu luồng và loại quy tắc kiểm tra ở mức khái niệm, do học viên đọc | Sao chép đặc tả, màn hình, câu chữ; agent không tự mở |
| Bộ testcase, testlog, test UX | Gợi ý loại lỗi thường gặp để thiết kế quy tắc và câu hỏi Kho C (diễn đạt lại bằng lời mình) | Nạp vào kho tri thức; dùng dữ liệu trong testlog |
| DATA_DESIGN, LLD, OA, SAD, OA_DBA Oracle, Sizing, SLA, sale kit, báo cáo hiệu năng | Không cần cho Mini-HIS | Dùng để thiết kế schema hay kiến trúc; mọi hình thức sao chép |
| UM (hướng dẫn sử dụng) | Không cần | Nạp vào Kho A |

- Agent chỉ được mở hai file xlsx danh sách chức năng. Muốn mở file khác phải hỏi học viên.
- Kết quả rút phạm vi ghi ở `docs/private/home_clinic_scope.md` (không commit).
- Nếu định nêu tên Home&Clinic trong đề án công khai: [cần xác minh] quyền với VNPT. Nếu không có quyền, viết "phần mềm quản lý phòng khám thương mại trong nước" và mô tả chức năng bằng lời mình.

### 9.3. Chức năng Mức 1 (12 màn hình)

| screen_code | Phân hệ > Màn hình | Chức năng tối thiểu | Vai trò |
|---|---|---|---|
| SIM-TD-01 | Tiếp đón > Đăng ký khám | Nhập hành chính và người nhà (giả lập); chọn đối tượng BHYT/dịch vụ; nhập thẻ BHYT giả lập, kiểm tra hạn thẻ, lấy mức hưởng theo mã quyền lợi trên thẻ; chọn dịch vụ khám và phòng khám; tiếp nhận lại người bệnh cũ; tiếp nhận từ lịch hẹn; xem trước phiếu đăng ký | Tiếp đón |
| SIM-TD-02 | Tiếp đón > Danh sách tiếp đón | Lọc theo ngày; tìm người bệnh; sửa hành chính; chỉ định thêm CLS hoặc thu khác | Tiếp đón |
| SIM-TD-03 | Tiếp đón > Hẹn khám | Danh sách hẹn; đặt hẹn cho khách cũ hoặc mới; sửa, hủy hẹn | Tiếp đón |
| SIM-KB-01 | Khám bệnh > Danh sách khám | Lọc theo phòng, ngày, trạng thái; gọi khám; chọn người bệnh | Bác sĩ |
| SIM-KB-02 | Khám bệnh > Khám lâm sàng | Sinh hiệu; bệnh sử; chẩn đoán chính và kèm theo theo ICD-10; xem lịch sử khám; xử trí (hẹn tái khám, chuyển phòng, chuyển viện, kê toa cho về); kết thúc khám | Bác sĩ |
| SIM-KB-03 | Khám bệnh > Chỉ định dịch vụ | Chỉ định XN, CĐHA, PTTT, thu khác; dùng mẫu chỉ định; chỉ sửa/xóa khi chưa thu tiền | Bác sĩ |
| SIM-KB-04 | Khám bệnh > Đơn thuốc | Kê đơn tại quầy hoặc mua ngoài; mẫu đơn; dùng lại đơn cũ; sổ tay thuốc (mẫu cách dùng); đánh dấu thuốc thuộc danh mục BHYT | Bác sĩ |
| SIM-KB-05 | Khám bệnh > Chuyển viện / Nghỉ hưởng BHXH | Nhập thông tin; xem trước giấy (mô phỏng) | Bác sĩ |
| SIM-VP-01 | Viện phí > Danh sách thu phí, Thu tiền | Chọn người bệnh; tách phần BHYT chi trả và người bệnh trả theo mức hưởng trên thẻ (mô phỏng); tạm ứng; thu tiền; xem trước bảng kê và phiếu thu | Thu ngân |
| SIM-VP-02 | Viện phí > Kiểm tra bảng kê | Chạy bộ quy tắc BK-xx (mục 9.6) trước khi chốt; hiển thị cảnh báo có mã lỗi và gợi ý sửa | Thu ngân, giám định |
| SIM-DM-01 | Danh mục và Hệ thống | Dịch vụ khám, dịch vụ CLS, thuốc vật tư, khung giá, mẫu chỉ định, mẫu đơn, khoa phòng, nhân viên giả lập và 4 vai trò, cấu hình (bật/tắt quy tắc) | Quản trị |
| SIM-HT-01 | Gửi yêu cầu hỗ trợ (riêng của Mini-HIS) | Tạo ticket mô phỏng; ghi người dùng đã hỏi trợ lý trước đó hay chưa | Mọi vai trò |

**Mức 2 (chỉ khi dư thời gian):**

| screen_code | Màn hình | Ghi chú |
|---|---|---|
| SIM-CLS-01 | Cận lâm sàng > Thực hiện xét nghiệm | Nhận bệnh phẩm, nhập và trả kết quả |
| SIM-CLS-02 | Cận lâm sàng > Thực hiện CĐHA | Mô tả, kết luận; không xử lý ảnh |
| SIM-DUOC-01 | Dược > Nhập kho, Duyệt xuất đơn người bệnh, Tra cứu tồn | Tồn kho rút gọn theo lô và hạn dùng |
| SIM-NGT-01 | Điều trị ngoại trú > Tờ điều trị, Phiếu chăm sóc, Kết thúc điều trị | Phần gần với EMR nhất; có thể thêm "ký mô phỏng" |
| SIM-BH-01 | BHYT > Tổng hợp dữ liệu XML bảng 1 | Danh sách trường lấy từ QĐ 130/QĐ-BYT và văn bản sửa đổi [cần xác minh] |

### 9.4. Mô hình dữ liệu Mini-HIS (thiết kế riêng, tiền tố `sim_`)

| Bảng | Cột chính |
|---|---|
| `sim_facility` | id, code, name (phòng khám giả lập), bhyt_facility_code_fake |
| `sim_department`, `sim_room` | khoa và phòng khám, phòng thực hiện CLS |
| `sim_employee`, `sim_user` | display_name giả lập; role ∈ {tiep_don, bac_si, thu_ngan, quan_tri} |
| `sim_patient` | id, code (`BN-TEST-xxxx`), full_name (giả lập), dob, sex, cccd_fake, phone_fake, address_fake |
| `sim_insurance_card` | id, patient_id, card_no_fake, benefit_code, benefit_rate, valid_from, valid_to, reg_facility_code |
| `sim_benefit_code` | benefit_code, benefit_rate, description, source_ref |
| `sim_appointment` | id, patient_id, appt_time, room_id, status |
| `sim_encounter` | id, patient_id, object_type (bhyt/dich_vu), card_id, room_id, exam_service_id, queue_no, status, started_at, ended_at, disposition (hen_tai_kham/chuyen_phong/chuyen_vien/ke_toa_ve) |
| `sim_vital_sign` | encounter_id, pulse, temperature, bp_sys, bp_dia, weight, height |
| `sim_icd10` | code, name_vi, valid_from, valid_to (mô phỏng đổi chế độ mã) |
| `sim_diagnosis` | id, encounter_id, icd_code, is_primary, text |
| `sim_service` | id, code, name, type (kham/xn/cdha/pttt/thu_khac), bhyt_covered, locked |
| `sim_drug` | id, code, active_ingredient, strength, unit, route, bhyt_covered, locked |
| `sim_price_frame` | id, item_type, item_id, price_bhyt, price_service, valid_from, valid_to |
| `sim_order_template`, `sim_rx_template`, `sim_drug_usage_note` | mẫu chỉ định, mẫu đơn, sổ tay thuốc |
| `sim_service_order` | id, encounter_id, service_id, qty, status (chua_thu/da_thu/da_thuc_hien), result_text |
| `sim_prescription`, `sim_prescription_item` | type (tai_quay/mua_ngoai); dòng thuốc: liều, số lượng, cách dùng |
| `sim_referral`, `sim_sick_leave` | chuyển viện; nghỉ hưởng BHXH |
| `sim_receipt` | id, encounter_id, type (thu/tam_ung/hoan_ung), amount, cashier_id, created_at |
| `sim_cost_item` | id, encounter_id, source, ref_id, qty, unit_price, bhyt_pay, patient_pay |
| `sim_rule` | rule_code, description, enabled, severity, source_ref |
| `sim_claim_check` | id, encounter_id, rule_code, message, created_at |
| `sim_config_flag` | key, value, description |
| `sim_support_ticket` | id, created_at, screen_code, category, asked_assistant, assistant_log_id, resolved_by (self/it), participant_code |
| `sim_task_event` | id, participant_code, task_code, condition (co_tro_ly/khong_tro_ly), event (start/end/error/help_open/ticket), ts |
| `sim_audit_log` | id, ts, actor_code, action, entity, entity_id |

Schema thiết kế từ đầu theo danh sách chức năng ở mục 9.3. Không đối chiếu và không mô phỏng theo DATA_DESIGN của Home&Clinic hay sơ đồ CSDL HIS AIO.

### 9.5. Dữ liệu tổng hợp

- Quy mô mặc định [Đề xuất]: 1 phòng khám giả lập, 6 phòng, 12 nhân viên, 300 người bệnh, 600 lượt khám, khoảng 80 dịch vụ, khoảng 120 thuốc vật tư. Seed cố định (42), sinh lại được.
- Họ tên sinh bằng Faker `vi_VN`. Mã người bệnh theo dạng `BN-TEST-xxxx`, bác sĩ theo dạng `BS TEST xx`. Số CCCD, thẻ BHYT, điện thoại dùng dải hoặc hậu tố riêng để không thể trùng người thật [cần bổ sung quy ước].
- ICD-10: khoảng 300 mã thường gặp ở phòng khám, lấy từ danh mục công khai theo TT 06/2026/TT-BYT và QĐ 1849/QĐ-BYT [cần xác minh file nguồn]. Có một vài mã gán `valid_to` để tạo tình huống mã hết hiệu lực.
- Dịch vụ và giá: tên dịch vụ phổ biến; giá lấy từ bảng giá công khai hoặc đặt giá giả lập, ghi rõ là giả lập.
- Thuốc: ghi theo tên hoạt chất, không dùng tên biệt dược.
- Có sẵn một số "ca có lỗi" để kiểm tra bảng kê bắt được, ví dụ thẻ hết hạn, thiếu chẩn đoán chính, giá ngoài khung.

### 9.6. Quy tắc nghiệp vụ mô phỏng

Mỗi quy tắc nằm trong `sim_rule`, bật/tắt được, và có `source_ref`:
- quy tắc dựa trên văn bản thì `source_ref` ghi số văn bản và điều/khoản, **phải khớp với một chunk trong Kho B**;
- quy tắc chỉ là hành vi phần mềm thì ghi `"quy tắc phần mềm Mini-HIS"`.

Mục đích là để câu hỏi lai ("vì sao bảng kê báo lỗi X, căn cứ ở đâu?") có đáp án nhất quán giữa Kho A-sim và Kho B.

| Mã | Quy tắc | Màn hình | source_ref |
|---|---|---|---|
| BK-01 | Thiếu chẩn đoán chính khi chốt bảng kê | SIM-VP-02 | quy tắc phần mềm Mini-HIS; căn cứ BHYT nếu có [cần xác minh] |
| BK-02 | Mã ICD không hợp lệ tại ngày khám | SIM-KB-02, SIM-VP-02 | TT 06/2026/TT-BYT [cần xác minh điều/khoản] |
| BK-03 | Thẻ BHYT hết hạn tại ngày khám nhưng vẫn tính BHYT chi trả | SIM-TD-01, SIM-VP-02 | [cần xác minh] |
| BK-04 | Dịch vụ hoặc thuốc không thuộc danh mục BHYT nhưng có phần BHYT chi trả | SIM-VP-02 | [cần xác minh] |
| BK-05 | Đơn giá khác khung giá còn hiệu lực tại ngày chỉ định | SIM-VP-02 | quy tắc phần mềm Mini-HIS |
| BK-06 | Đơn thuốc mua ngoài nhưng có dòng tính tiền | SIM-KB-04, SIM-VP-02 | quy tắc phần mềm Mini-HIS |
| BK-07 | Kết thúc khám chưa có xử trí | SIM-KB-02 | quy tắc phần mềm Mini-HIS |
| UI-01 | Không sửa, xóa chỉ định đã thu tiền | SIM-KB-03 | quy tắc phần mềm Mini-HIS |
| UI-02 | Chỉ thực hiện CLS sau khi đã thu tiền (cờ bật/tắt) | Mức 2 | quy tắc phần mềm Mini-HIS |

Mức hưởng BHYT **không** tự suy luận theo luật. Mini-HIS lấy theo mã quyền lợi trên thẻ giả lập qua bảng `sim_benefit_code`, vì quy định về mức hưởng phức tạp và hay thay đổi. Trợ lý trả lời phần pháp lý từ Kho B.

### 9.7. HDSD Mini-HIS (Kho A profile `sim`)

- Viết sau khi giao diện Mức 1 đã khóa.
- Cùng khuôn với HDSD HIS-AIO-CLOUD, để một bộ phân tích dùng được cho cả hai profile. Mỗi quy trình có mã `QT-SIM-x.y`, bảng thông tin (Mục đích, Vai trò, Menu, Điều kiện trước), Các bước thực hiện, Kết quả mong đợi, Lưu ý. Chỗ chưa chắc đánh dấu `[CẦN XÁC NHẬN]`.
- Quy mô khoảng 40–60 quy trình [Đề xuất] phủ 12 màn hình. Thêm phần **"Thông báo lỗi và cách xử lý"** cho mỗi mã BK-xx và UI-xx; đây là nguồn chính cho câu hỏi "vì sao không làm được".
- Agent được sinh bản nháp bằng cách đọc route, template và quy tắc trong code. Học viên duyệt và sửa. Lịch sử phiên bản ghi rõ phần nào do agent sinh.
- Nguồn viết bằng markdown → pandoc ra docx → LibreOffice ra PDF, để có số trang cho trích dẫn.
- **Kiểm tra nhất quán tự động:** mọi `menu_path`, tên nút, tên ô trong HDSD Mini-HIS phải tồn tại trong template của Mini-HIS (test so khớp). Đổi giao diện thì phải cập nhật HDSD Mini-HIS và tăng `kb_version`.

### 9.8. Nhúng trợ lý theo ngữ cảnh

- Mỗi template có `<div id="kb-assistant" data-screen-code="SIM-KB-02"></div>`. Widget gửi `screen_code` kèm câu hỏi.
- `configs/minihis.yaml` khai báo `screen_map`, ví dụ: `SIM-KB-02: {menu_path: "Khám bệnh > Khám lâm sàng", qt_prefix: ["QT-SIM-4"]}`.
- `context_boost` nhân điểm các chunk Kho A khớp màn hình. Mặc định **tắt**. Chỉ thử như một biến thể riêng (đóng góp phụ), không trộn vào ablation chính.

### 9.9. Hỗ trợ thử nghiệm khả dụng cục bộ

- Kịch bản nhiệm vụ đặt ở `minihis/tasks/*.yaml`, gồm `task_code`, mô tả, dữ liệu khởi tạo, tiêu chí hoàn thành. Tiêu chí được **tự kiểm** bằng truy vấn minihis-db, ví dụ "lượt khám của BN-TEST-0007 có chẩn đoán chính hợp lệ và bảng kê không còn lỗi BK".
- **Kịch bản sự cố:** nhiệm vụ cài sẵn một tình huống bị chặn (ví dụ BK-03). Người tham gia tự chọn hỏi trợ lý hay bấm "Gửi yêu cầu hỗ trợ". Từ đó đo, ngay trong phòng thử nghiệm, tỷ lệ tự giải quyết và thời gian đến khi giải quyết. Đây là chỉ số thay thế cục bộ cho "giảm ticket" (mục 10.8).
- Ghi sự kiện thời gian vào `sim_task_event`. Có bộ sinh thứ tự đối trọng (Latin square) cho thiết kế trong-chủ-thể: cùng người làm nhiệm vụ có và không có trợ lý, trên hai bộ ca tương đương.
- Có trang khảo sát `/survey/sus` và `/survey/utaut`, chỉ lưu `participant_code`. Bản dịch tiếng Việt của SUS và UTAUT phải dùng bản đã có trong nghiên cứu công bố [cần xác minh].
- Xuất CSV ẩn danh để phân tích.

### 9.10. Khảo sát CSDL HIS AIO (tùy chọn, chỉ để tham khảo)

Không bắt buộc cho Mức 1. Chỉ dùng khi cần đối chiếu một khái niệm nghiệp vụ, ví dụ cách một HIS thật tách lượt khám với đợt điều trị. Tuân thủ R1–R3, dùng DataGrip MCP với các công cụ đọc.

```sql
-- Đầu phiên
SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;

-- Xác minh engine (GĐ3)
SELECT version();

-- Tìm bảng theo từ khóa nghiệp vụ (chỉ tên bảng)
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_name ~* '(patient|encounter|visit|opd|prescri|order|service|item|icd|department|room|receipt|invoice)'
ORDER BY 1, 2;

-- Tên và kiểu cột của một bảng trong danh sách trắng (không đọc dữ liệu)
SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = :schema AND table_name = ANY(:whitelist)
ORDER BY table_name, ordinal_position;

-- Quy mô ước lượng (thống kê hệ thống, không đọc dòng)
SELECT relname, n_live_tup
FROM pg_stat_user_tables
ORDER BY n_live_tup DESC
LIMIT 50;
```

Ghi chú ở `docs/private/his_aio_notes.md` (không commit): chỉ ghi khái niệm, không dán DDL, không có dòng dữ liệu.

---

## 10. Khối C – Kho C và đánh giá

### 10.1. Định dạng Kho C (JSONL)

```json
{
  "id": "C-0001",
  "nhom": "thao_tac",
  "cau_hoi": "…",
  "gold_answer": "…",
  "gold_anchors": [
    {"kho": "A", "ten_tai_lieu": "HDSD … Khám bệnh, điều trị và CLS", "muc": "QT-3.2"},
    {"kho": "B", "so_van_ban": "130/QĐ-BYT", "dieu": null, "khoan": null, "phu_luc": "1", "bang": "1"}
  ],
  "gold_citations": ["[HDSD Khám bệnh, điều trị và CLS – Mục QT-3.2, tr. 14]"],
  "kb_profile": "sim",
  "as_of_date": "2027-01-15",
  "nguon_cau_hoi": "tap_huan",
  "nguoi_bien_soan": "R1",
  "nguoi_duyet": "R2",
  "da_khu_dinh_danh": true,
  "split": "dev",
  "ghi_chu": ""
}
```

- `nhom` ∈ {`thao_tac`, `bhyt`, `lai`, `ngoai_pham_vi`}. `nguon_cau_hoi` ∈ {`tap_huan`, `ticket`, `chuyen_gia`, `testcase`}.
- **Neo gold theo anchor, không theo `chunk_id`.** `chunk_id` thay đổi mỗi khi chunk lại; lúc chạy đánh giá, `src/eval/anchors.py` tự quy anchor về `chunk_id` của phiên bản kho hiện tại. Anchor không quy được là lỗi, phải dừng.

### 10.2. Quy mô và các tập con

| Tập | Quy mô | Mục đích |
|---|---|---|
| Kho C chính | 200–300 câu, đủ 3 nhóm | Recall@k, MRR, chất lượng trả lời |
| `ood.jsonl` | ≥ 30 câu ngoài phạm vi | Tỷ lệ từ chối đúng |
| `expired_trap.jsonl` | ≥ 20 câu mà văn bản hết hiệu lực "trả lời được" | Tỷ lệ trích dẫn văn bản hết hiệu lực (kỳ vọng ≈ 0 khi bật lọc) |

- Kho C chính thuộc profile `sim`: câu thao tác hỏi về Mini-HIS, câu BHYT hỏi về Kho B, câu lai kết hợp cả hai (ví dụ "bảng kê báo BK-03 nghĩa là gì, căn cứ ở đâu?"). Câu nhóm `bhyt` không phụ thuộc HIS nên dùng lại được cho profile `bv`.
- Nếu có thực địa: thêm Kho C-bv từ ticket hypercare đã khử định danh, báo cáo riêng.
- Chia dev/test 30/70, phân tầng theo nhóm [Đề xuất – cần kiểm chứng]. Tinh chỉnh chỉ trên dev.
- **Khóa tập test:** ghi SHA-256 của `test.jsonl` vào một ADR trước lần chạy test đầu tiên. Lần chạy test nào cũng kiểm tra lại hash này.

### 10.3. Kiểm soát rò rỉ (leakage)

- Câu hỏi sinh từ testcase gắn `nguon_cau_hoi = testcase` và được báo cáo riêng. Thêm biến thể chạy với testcase bị loại khỏi chỉ mục.
- Người viết Kho A và người viết Kho C trùng nhau thì câu hỏi dễ "nói đúng giọng" tài liệu. Ở profile `sim` rủi ro này cao hơn, vì học viên viết cả Mini-HIS, HDSD Mini-HIS và câu hỏi. Biện pháp:
  - ít nhất 30% câu do người thứ hai viết chỉ bằng cách dùng thử Mini-HIS, không đọc HDSD Mini-HIS (`nguon_cau_hoi = chuyen_gia`);
  - thêm các câu người tham gia tự hỏi trong thử nghiệm khả dụng (M8), lưu sau khi lọc PII;
  - báo cáo kết quả theo `nguon_cau_hoi`.

### 10.4. Chấm điểm chuyên gia

- Hai người chấm độc lập. Học viên **không** là một trong hai. Câu BHYT ưu tiên người làm giám định hoặc phòng BHYT; câu thao tác ưu tiên key user hoặc CNTT của BV.
- Thang 0–2 cho Faithfulness, Answer Relevance, Trích dẫn đúng nguồn; có hướng dẫn chấm kèm ví dụ.
- Người chấm không biết câu trả lời sinh từ cấu hình nào.
- Tính Cohen's Kappa (có trọng số, vì thang thứ bậc) **trước** khi hòa giải bất đồng.
- Ngân sách chấm: chấm đầy đủ cấu hình cuối trên tập test, cộng một mẫu khoảng 50 câu cho cấu hình so sánh [Đề xuất – cần kiểm chứng; phụ thuộc thời gian của chuyên gia].

### 10.5. Chỉ số

| Nhóm | Chỉ số | Cách tính |
|---|---|---|
| Truy xuất | Recall@3, Recall@5, MRR | So với chunk quy từ anchor; báo cáo theo từng nhóm câu hỏi |
| Định tuyến | Accuracy, ma trận nhầm lẫn | So với `nhom` |
| Trả lời | Faithfulness, Relevance, tỷ lệ trích dẫn đúng | Điểm chuyên gia + Kappa |
| Guardrail | Tỷ lệ trả lời có trích dẫn hợp lệ hoặc là câu từ chối chuẩn (DoD: 100%); tỷ lệ từ chối đúng trên `ood`; tỷ lệ từ chối sai trên câu trong phạm vi; tỷ lệ trích dẫn văn bản hết hiệu lực trên `expired_trap` | Tự động |
| Hiệu năng | Độ trễ p50/p95 | Ghi theo cấu hình máy |
| Vận hành | Xem mục 10.8 | Thực địa |
| Chấp nhận | SUS, UTAUT | Bảng hỏi |

### 10.6. Thí nghiệm loại bỏ (ablation) và kiểm định

- **Bắt buộc** (NGUYEN_TAC 7.2): 01 BM25 → 02 Dense → 03 Hybrid → 04 Hybrid + Reranker → 05 Hybrid + Reranker + Lọc hiệu lực.
- **Biến thể phụ** [Đề xuất]: model embedding (AITeamVN so với bge-m3); `context_boost` bật/tắt; chính sách chunk (300–500 từ so với mỗi chunk một QT).
- Chỉ số truy xuất chạy cho cả 5 cấu hình mà không cần LLM. Chỉ số sinh câu trả lời chạy cho 04 và 05.
- Kiểm định theo cặp từng câu hỏi: McNemar cho hit@k; Wilcoxon cho reciprocal rank; bootstrap khoảng tin cậy 95% [Đề xuất – cần kiểm chứng].

### 10.7. Tái lập

Mỗi lần chạy tạo `reports/<YYYYMMDD-HHMM>_<config>/` chứa: bản sao config, hash manifest kho tri thức, digest model Ollama, commit git, seed, hash tập test, `results.json` và `per_question.csv`.

### 10.8. Đánh giá vận hành

**(a) Cục bộ trên Mini-HIS (chính, M8)**

| Chỉ số | Cách đo |
|---|---|
| Thời gian hoàn thành nhiệm vụ | Thiết kế trong-chủ-thể có đối trọng, có trợ lý và không có trợ lý (mục 9.9) |
| Tỷ lệ tự giải quyết sự cố | Trong kịch bản sự cố: số người tự xử lý xong nhờ trợ lý, chia cho tổng số người gặp sự cố |
| Tỷ lệ gửi yêu cầu hỗ trợ | Số ticket mô phỏng trên mỗi nhiệm vụ, so sánh có/không có trợ lý; dùng làm chỉ số thay thế cho "giảm ticket" |
| Thời gian đến khi giải quyết | Từ sự kiện `error` đến `end` |
| SUS, UTAUT | Sau phiên thử |

Giới hạn phải nêu trong báo cáo: đây là bằng chứng trong phòng thử nghiệm, trên phần mềm mô phỏng và dữ liệu giả lập. Nó **không** chứng minh mức giảm ticket tại bệnh viện.

Cỡ mẫu người tham gia và cách tuyển (nhân viên y tế thật hay sinh viên y): [cần bổ sung]. Kết quả phụ thuộc nhiều vào đối tượng này.

**(b) Thực địa (tùy chọn, M8b, chỉ khi được phép)**

- **Baseline:** đếm ticket theo khoa, quy về số ticket trên 100 người dùng mỗi ngày, **trước** khi mở trợ lý. Kênh ticket và cách trích xuất [cần bổ sung].
- **Nhiễu cần xử lý:** sau go-live, ticket tự giảm theo thời gian vì người dùng quen dần. So sánh trước/sau đơn thuần sẽ quy nhầm mức giảm đó cho trợ lý. Đề xuất triển khai **so le theo khoa**: một nhóm khoa dùng trợ lý trước, nhóm còn lại dùng sau. So sánh tỷ lệ ticket giữa hai nhóm trong cùng khoảng thời gian, hoặc dùng chuỗi thời gian ngắt quãng. Thiết kế này phải được BV đồng ý. [Đề xuất – cần kiểm chứng]
- **Chỉ số tự giải quyết (đại diện):** phiên có câu trả lời không bị từ chối, có phản hồi "hữu ích", và trong vòng 2 giờ không có ticket cùng khoa, cùng màn hình [Đề xuất định nghĩa]. Đây là chỉ số yếu, phải nêu giới hạn trong báo cáo.

---

## 11. Kiểm thử phần mềm

| Nhóm | Nội dung kiểm thử | Tiêu chí đạt |
|---|---|---|
| `text_norm` | Chuẩn hóa NFC; giữ nguyên `130/QĐ-BYT`, `13/2025/TT-BYT`, `QT-3.2`, `J18.9` | 100% fixture |
| `chunker` | Không cắt giữa một bước hay một điểm; chunk trong khoảng 300–500 từ (trừ trường hợp đã ghi ADR) | 100% fixture |
| `kho_b_legal` | Tách đúng Chương/Điều/Khoản/Điểm; tách bảng phụ lục không vỡ dòng | 100% fixture |
| `temporal_filter` | Loại văn bản hết hiệu lực, chưa hiệu lực, điều đã bị thay thế; giữ văn bản hết hiệu lực một phần | 100% fixture |
| `citation` | Nhận nhãn hợp lệ; bắt nhãn bịa; bắt nhãn đúng định dạng nhưng không có trong `top` | 100% fixture |
| `router` | Bộ câu mẫu A/B/AB | ≥ mục tiêu [cần bổ sung] |
| `pii_scrub` | Tập PII giả | recall ≥ ngưỡng [cần bổ sung] |
| API | Hợp đồng JSON, mã lỗi | Pass |
| Offline | Chạy compose với mạng `internal`; `/api/ask` vẫn trả lời; `pytest-socket` làm test thất bại nếu có kết nối ra host ngoài | Pass |
| End-to-end | 10 câu cố định (fixture tài liệu nhỏ, không dùng tài liệu nội bộ) | Pass |

---

## 12. Lộ trình và milestone

Tuần tính từ ngày bắt đầu code. Mốc ngày thật theo lịch đăng ký của trường [cần bổ sung]. Mini-HIS đi trước Kho A-sim, vì phải có phần mềm thì mới viết được HDSD và sinh câu hỏi thao tác.

| Milestone | Tuần | Nội dung | DoD |
|---|---|---|---|
| M0 Khởi tạo | 1 | Repo, compose, Postgres + pgvector, Ollama và các model tải sẵn để chạy offline, `/api/health`, CI chạy pytest; viết ADR-0001 về công nghệ; rút phạm vi từ 2 file xlsx Home&Clinic vào `docs/private/home_clinic_scope.md` | `make up`, `make health`, `make offline-check` đều pass |
| M1 Kho B | 2–3 | Sổ đăng ký 15–20 văn bản đã kiểm tra chéo; parser Điều/Khoản và bảng phụ lục; lọc hiệu lực | 100% văn bản có dòng trong sổ, đã ghi người kiểm tra; test `temporal_filter` pass |
| M2 Mini-HIS Mức 1 | 3–5 (tối đa 3 tuần) | Schema `sim_*`, dữ liệu tổng hợp, 12 màn hình, quy tắc BK/UI có `source_ref`, chỗ nhúng widget, ghi thời gian nhiệm vụ, ticket mô phỏng | Test tự động luồng tiếp đón → khám → chỉ định → đơn → thu tiền → kiểm tra bảng kê pass; 5 kịch bản thử nghiệm chạy không lỗi chặn; khóa giao diện |
| M3 HDSD Mini-HIS và nạp Kho A | 5–6 | Viết HDSD Mini-HIS (40–60 quy trình + phần thông báo lỗi); nạp profile `sim`; nạp profile `bv` nếu đã có quyền dùng | Test so khớp HDSD Mini-HIS ↔ template pass; 100% chunk có `muc`; tỷ lệ chunk có `trang` [cần bổ sung mục tiêu] |
| M4 Truy xuất + bộ đánh giá | 6–7 | Kho C v0 (≥ 100 câu: thao tác trên Mini-HIS, BHYT, lai); `anchors.py`; ablation 01–05 phần truy xuất trên dev | Bảng Recall@3/5, MRR theo nhóm câu hỏi |
| M5 Sinh câu trả lời | 7–8 | Prompt, kiểm tra trích dẫn, từ chối, disclaimer, API, widget nhúng vào Mini-HIS, lọc PII | Trên dev: 100% câu trả lời có trích dẫn hợp lệ hoặc là câu từ chối chuẩn; đo p95 trên Mac |
| M6 Kho C đầy đủ | 9 | 200–300 câu, có câu do người thứ hai viết; thêm `ood`, `expired_trap`; hiệu chỉnh ngưỡng trên dev; khóa tập test | Hash tập test ghi trong ADR; `threshold` khác null |
| M7 Đánh giá offline | 10–11 | Chạy đủ 5 cấu hình trên test; chấm đôi; tính Kappa | Có bảng kết quả theo từng nhóm câu hỏi và hệ số Kappa |
| M8 Thử nghiệm khả dụng cục bộ | 11–12 | Thử trong-chủ-thể trên Mini-HIS (có/không trợ lý), kịch bản sự cố, SUS, UTAUT | Có số liệu thời gian nhiệm vụ, tỷ lệ tự giải quyết, SUS, UTAUT |
| M8b Thực địa (tùy chọn) | 12–14 | Chỉ khi BV và DTMed cho phép: profile `bv`, trợ lý dạng web trong LAN, thiết kế so le theo khoa (mục 10.8) | Có số liệu ticket theo khoa |
| M9 Đóng gói | 15–16 | Báo cáo kết quả, diễn giải theo góc độ quản lý y tế; hướng dẫn chạy lại | Đạt checklist ở NGUYEN_TAC mục 11 (phần nào phụ thuộc thực địa thì ghi rõ) |

---

## 13. Rủi ro kỹ thuật

| Rủi ro | Dấu hiệu | Biện pháp |
|---|---|---|
| Máy thực địa (nếu có M8b) không đủ tài nguyên cho LLM 9B, embedding và reranker. Tài liệu dự án ghi máy chủ hiện có của BV (R750) chỉ có 1×16 GB RAM | p95 quá dài | Kiểm định cục bộ trên Mac không bị ảnh hưởng. Với thực địa: đo trước. Phương án: máy chuyên dụng trong LAN BV [cần bổ sung kinh phí]; model nhỏ hơn; giảm `num_ctx`; reranker nhẹ hơn. Ghi ADR |
| QĐ 130 chủ yếu là bảng phụ lục, chunk theo Điều/Khoản không dùng được | Recall nhóm `bhyt` thấp | Chunk theo bảng; định dạng trích dẫn phụ lục (mục 8.2) |
| Chunk tối thiểu 300 từ gộp nhiều QT ngắn, làm giảm độ chính xác trích dẫn | Trích dẫn đúng tài liệu nhưng sai mục | Biến thể "mỗi chunk một QT" ở dev; quyết định bằng số liệu, ghi ADR |
| DOCX không có số trang cố định | Nhiều chunk có `trang = null` | Render PDF bằng LibreOffice; báo cáo tỷ lệ thiếu trang |
| Văn bản sửa đổi chồng lớp | Trả lời theo điều đã bị thay | Hiệu lực cấp chunk; dùng VBHN nếu có |
| Gold lệch khi chunk lại | Recall tụt bất thường | Neo theo anchor (mục 10.1) |
| LLM nhỏ không tuân thủ định dạng trích dẫn | Tỷ lệ từ chối vì trích dẫn không hợp lệ cao | Nhãn dựng sẵn; kiểm tra + thử lại một lần; so sánh Qwen và Gemma |
| Người dùng nhập thông tin người bệnh vào ô chat | `pii_detected` cao | Dòng nhắc trên giao diện; lọc PII; không log bản gốc |
| Ticket tự giảm sau go-live | Mức giảm "đẹp" nhưng không quy được cho trợ lý | Thiết kế so le theo khoa (mục 10.8) |
| Mini-HIS phình phạm vi (Home&Clinic có hàng chục chức năng) | M2 trễ quá 1 tuần | Chỉ làm 12 màn hình Mức 1; cắt tiếp về các màn hình mà kịch bản thử nghiệm cần; bỏ Mức 2 |
| Dùng tài liệu nội bộ VNPT Home&Clinic quá mức cho phép | Có câu chữ, màn hình, cấu trúc dữ liệu giống tài liệu gốc trong repo hoặc đề án | R12; chỉ dùng 2 file danh sách chức năng; tự thiết kế schema và giao diện; [cần xác minh] quyền nếu nêu tên sản phẩm |
| Thiên lệch vì một người viết cả Mini-HIS, HDSD Mini-HIS và câu hỏi | Kết quả profile `sim` cao bất thường so với câu của người thứ hai | Mục 10.3; báo cáo theo nguồn câu hỏi |
| HDSD Mini-HIS lệch với Mini-HIS sau khi sửa giao diện | Test so khớp thất bại | R13; khóa giao diện ở cuối M2 |
| Quy tắc BHYT trong Mini-HIS mâu thuẫn với Kho B | Câu lai có thao tác và căn cứ không khớp | `source_ref` bắt buộc; mức hưởng lấy theo thẻ giả lập, không tự suy luận theo luật |
| Kiểm định chỉ có số liệu cục bộ, trong khi thuyết minh hứa đo tác động vận hành tại đơn vị | Hội đồng hỏi "giảm ticket ở đâu?" | Nói rõ phạm vi bằng chứng (mục 10.8a); M8b nếu được phép; chỉnh thuyết minh (mục 17) |
| Quyền dùng HDSD HIS-AIO (tài liệu đề tên công ty khác) | Chưa có xác nhận khi cần M8b | Profile `sim` không phụ thuộc; xin xác nhận bằng văn bản từ DTMed trước M8b |
| Không có ticket thật | Kho C thiếu câu thật | Dùng câu từ người thứ hai và từ người tham gia thử nghiệm (mục 10.3); báo cáo riêng theo nguồn |

---

## 14. Lệnh Makefile

Xem `Makefile` và `README.md`.

---

## 15. Checklist trước khi chạy thử nghiệm

**Thử nghiệm khả dụng cục bộ (M8):**
- [ ] Phiếu đồng ý tham gia; người tham gia chỉ có `participant_code`.
- [ ] Kịch bản nhiệm vụ và kịch bản sự cố đã chạy thử với 1 người; tiêu chí hoàn thành tự kiểm pass.
- [ ] Hai bộ ca tương đương cho điều kiện có/không có trợ lý; thứ tự đối trọng đã sinh.
- [ ] Banner minh bạch AI, dòng nhắc PII, disclaimer hiển thị đúng.
- [ ] Đã khóa tập test và hiệu chỉnh ngưỡng trên dev; `make offline-check` pass.

**Thực địa (M8b, tùy chọn):**
- [ ] Có văn bản đồng ý của BV về thử nghiệm, phạm vi khoa, cách thu ticket [cần bổ sung].
- [ ] Có xác nhận của DTMed về quyền dùng HDSD và về việc không tích hợp vào HIS thật.
- [ ] `make offline-check` pass trên máy thực địa; đã đo baseline ticket theo khoa.
- [ ] Hướng dẫn sử dụng 1 trang cho người dùng thử nghiệm.

---

## 16. Việc cần xác minh hoặc bổ sung

| # | Việc | Hỏi ai / làm gì |
|---|---|---|
| 1 | Có thử thực địa (M8b) hay chỉ kiểm định cục bộ; nếu chỉ cục bộ thì sửa thuyết minh tương ứng | Học viên và GVHD |
| 2 | Quyền dùng tài liệu Home&Clinic (dù chỉ để lấy danh sách chức năng) và có được nêu tên sản phẩm trong đề án hay không | Học viên tự đánh giá; VNPT nếu nêu tên |
| 3 | Người thứ hai viết câu hỏi Kho C; hai người chấm độc lập | Học viên |
| 4 | Người tham gia thử nghiệm khả dụng: số lượng, đối tượng (nhân viên y tế thật hay sinh viên y), cách tuyển | Học viên và GVHD |
| 5 | Engine và phiên bản CSDL HIS AIO (chỉ để tham khảo) | `SELECT version();` |
| 6 | Quyền dùng bộ HDSD HIS-AIO và testcase (chỉ cần cho M8b) | DTMed |
| 7 | Cấu hình máy thực địa; kênh ticket hypercare (chỉ cần cho M8b) | CNTT BV, đội dự án |
| 8 | Tag Ollama của Qwen3.5-9B và Gemma 4; số chiều vector của từng model embedding | Lúc cài đặt |
| 9 | Tồn tại và giấy phép của reranker tiếng Việt (nếu dùng) | Model card |
| 10 | VBHN của từng văn bản Kho B (nếu có); URL chính thống cho từng file trong thư mục `VB` | Cổng BYT, BHXH, vbpl.vn |
| 11 | Danh sách trường XML theo QĐ 130 và các văn bản sửa đổi (chỉ cần cho Mức 2) | Văn bản gốc |
| 12 | File danh mục ICD-10 và bảng giá DVKT công khai để sinh dữ liệu Mini-HIS | Văn bản gốc |
| 13 | Bản dịch tiếng Việt của SUS và UTAUT đã được dùng trong nghiên cứu công bố | Tài liệu tham khảo |
| 14 | Định dạng mã người bệnh, mã hồ sơ của HIS-AIO (để viết regex lọc PII) | Định dạng mã của Mini-HIS do mình đặt; với profile `bv` thì khảo sát theo mục 9.10, chỉ đọc tên và kiểu cột |
| 15 | Mục tiêu số cho độ chính xác định tuyến, recall bộ lọc PII, tỷ lệ chunk có số trang | Học viên và GVHD |

---

## 17. Điểm nên chỉnh trong thuyết minh để khớp với code

| Chỗ trong thuyết minh | Vấn đề | Đề xuất sửa |
|---|---|---|
| "Quyết định 130/QĐ-BYT sửa đổi về chuẩn dữ liệu EMR" | QĐ 130 là chuẩn dữ liệu đầu ra phục vụ giám định, thanh toán BHYT (XML), không phải chuẩn EMR. EMR thuộc TT 13/2025/TT-BYT | Sửa câu chữ |
| "công trình ứng dụng đầu tiên" | Không chứng minh được bằng phạm vi tìm kiếm có giới hạn | "Chưa tìm thấy công bố khoa học nào về …" |
| "tới 96,6% nhân viên y tế …" | Số liệu từ một khảo sát tại một bệnh viện (150 người), không phải "các cơ sở y tế" | Ghi rõ nguồn, cỡ mẫu, phạm vi |
| Chỉ số "giảm xuất toán BHYT" (mục VIII.1) | Không đo được trong khung đề án, và trợ lý tra cứu không trực tiếp quyết định kê khai | Dùng chỉ số đại diện: độ chính xác trả lời nhóm `bhyt`, tỷ lệ trích dẫn văn bản hết hiệu lực |
| "Tỷ lệ giảm ticket hỗ trợ CNTT" (so sánh trước/sau) | Bị nhiễu do ticket tự giảm sau go-live | Bổ sung thiết kế so le theo khoa (mục 10.8) |
| "Tuân thủ 100% quy định an toàn thông tin" | Khẳng định tuyệt đối | "Thiết kế để không xử lý dữ liệu người bệnh và không gửi dữ liệu ra ngoài" |
| Nguồn Kho A trong thuyết minh: "7 bộ tài liệu HDSD hệ thống HIS … tài liệu đào tạo nội bộ bệnh viện" | Kiểm định chính nay dùng HDSD Mini-HIS trên Mini-HIS | Mô tả hai profile `sim`/`bv` và lý do dùng môi trường mô phỏng (không dữ liệu người bệnh, kiểm soát được, tái lập được) |
| "Đánh giá thực địa (online evaluation) … đo trực tiếp các chỉ số vận hành bệnh viện" ở phần khoảng trống | Nếu chỉ kiểm định cục bộ thì không đo được chỉ số vận hành thật | Viết lại khoảng trống và chỉ số theo mục 10.8a; giữ thực địa là phần mở rộng nếu được phép |
