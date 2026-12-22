# Mini-HIS

Phần mềm phòng khám ngoại trú giả lập, chạy trên một máy, để kiểm định **trợ lý tri thức AI (RAG)** tiếng Việt. Trợ lý trả lời về thao tác phần mềm và quy định Bộ Y tế – BHYT, luôn kèm nguồn, và từ chối khi không chắc.

> Bản nghiên cứu, dữ liệu tổng hợp. Không dùng cho khám chữa bệnh hay kê khai BHYT thật.

## Chạy thử

Cần có [uv](https://docs.astral.sh/uv/). `make build` cần thêm pandoc và LibreOffice, nhưng lần đầu chưa cần vì kho tri thức đã có sẵn.

```
make setup
make run
```

Mở http://127.0.0.1:8000. Nhập tài liệu của đơn vị tại http://127.0.0.1:8000/nguon: chọn thư mục, xem lại ngày hiệu lực, duyệt, bấm **Áp dụng vào trợ lý**, rồi hỏi tại `/tro-ly`.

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
| `minihis/` | Phần mềm phòng khám |
| `src/` | Trợ lý RAG và bộ đánh giá. Sẽ tách thành dịch vụ riêng, HIS gọi qua API (`ho-so/09_API.md`) |

Cấu hình nằm trong một file `config.yaml`. Bảng "muốn đổi gì thì sửa ở đâu": `ho-so/06_CAU_HINH.md`.

## Lệnh

| Lệnh | Việc |
|---|---|
| `make run` | Chạy phần mềm và trợ lý |
| `make test` | Kiểm thử, gồm cả kiểm tra tài liệu khớp phạm vi |
| `make pham-vi` | Phạm vi đã đổi gì, ảnh hưởng tới đâu |
| `make pham-vi-chot LY_DO="…"` | Chốt phạm vi, ghi nhật ký |
| `make build` | Nạp lại kho tri thức sau khi sửa HDSD, thêm văn bản |
| `make eval`, `make ablation` | Đo trợ lý; báo cáo ở `reports/` |
| `make answers`, `make online` | Phiếu cho hai người chấm; kết quả thử nghiệm khả dụng |
| `make reset` | Sinh lại dữ liệu giả lập |
