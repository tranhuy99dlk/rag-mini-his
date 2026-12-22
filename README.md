# rag-mini-his

Xây dựng và kiểm nghiệm trợ lý tri thức AI tiếng Việt (RAG) chạy cục bộ hỗ trợ vận hành quy trình HIS/EMR và tra cứu pháp quy y tế - BHYT trong giai đoạn chuyển đổi số tại cơ sở y tế.

**Mini-HIS** là phần mềm phòng khám ngoại trú giả lập, chạy trên một máy, để kiểm định **trợ lý tri thức AI (RAG)** tiếng Việt. Trợ lý trả lời về thao tác phần mềm và quy định Bộ Y tế – BHYT, luôn kèm nguồn, và từ chối khi không chắc.

> Bản nghiên cứu, dữ liệu tổng hợp. Không dùng cho khám chữa bệnh hay kê khai BHYT thật.

## Chạy thử

Cần có [uv](https://docs.astral.sh/uv/). `make build` cần thêm pandoc và LibreOffice, nhưng lần đầu chưa cần vì kho tri thức đã có sẵn. Muốn nhập PDF ảnh quét thì cài thêm `brew install tesseract tesseract-lang` (ADR-0008).

```
make setup
make run
```

`make run` mở **hai chương trình** (ADR-0005), lần đầu tự tạo khóa API vào `.env`:

| Chương trình | Địa chỉ | Việc |
|---|---|---|
| Mini-HIS | http://127.0.0.1:8000 | Phần mềm phòng khám, có nút **Hỏi trợ lý** ở mỗi màn hình |
| Trợ lý RAG | http://127.0.0.1:8001/tro-ly | Hỏi trực tiếp; **Nguồn tài liệu** tại `/nguon`: chọn thư mục, xem lại ngày hiệu lực, duyệt, bấm **Áp dụng vào trợ lý** |

Mini-HIS gọi trợ lý qua `POST /api/v1/ask` bằng khóa giữ ở máy chủ (`ho-so/09_API.md`). Tắt trợ lý thì Mini-HIS vẫn dùng bình thường. Chạy riêng: `make run-his`, `make run-tro-ly`.

 Chế độ mặc định `demo` **chưa dùng LLM**: trợ lý trả nguyên văn đoạn tìm được.

## Chạy với model thật

Cài Ollama, sau đó:

```
make models
make calibrate MODE=real
```

Điền hai số vừa in ra vào `modes.real.retrieval.threshold` trong `config.yaml`, rồi `make run MODE=real`.

## Bốn thư mục cần biết

| Thư mục | Nội dung |
|---|---|
| `ho-so/` | Phạm vi, yêu cầu, quy trình, testcase. **Muốn đổi gì thì bắt đầu ở đây**, xem `ho-so/README.md` |
| `docs/bo_tai_lieu/` | Bộ 1: ký điện tử và hồ sơ. Bộ 2: kiểm tra hồ sơ, XML. Trợ lý đọc cả hai |
| `minihis/` | Phần mềm phòng khám, cổng 8000. `ket_noi.py` là đầu nối gọi trợ lý |
| `src/` | Trợ lý RAG và bộ đánh giá, cổng 8001. Không import `minihis/`; HIS gọi qua API (`ho-so/09_API.md`) |

Cấu hình nằm trong một file `config.yaml`. Bảng "muốn đổi gì thì sửa ở đâu": `ho-so/06_CAU_HINH.md`.

## Lệnh

| Lệnh | Việc |
|---|---|
| `make run` | Chạy Mini-HIS (8000) và trợ lý (8001) |
| `make test` | Kiểm thử, gồm cả kiểm tra tài liệu khớp phạm vi |
| `make pham-vi` | Phạm vi đã đổi gì, ảnh hưởng tới đâu |
| `make pham-vi-chot LY_DO="…"` | Chốt phạm vi, ghi nhật ký |
| `make build` | Nạp lại kho tri thức sau khi sửa HDSD, thêm văn bản |
| `make eval`, `make ablation` | Đo trợ lý; báo cáo ở `reports/` |
| `make answers`, `make online` | Phiếu cho hai người chấm; kết quả thử nghiệm khả dụng |
| `make reset` | Sinh lại dữ liệu giả lập |
