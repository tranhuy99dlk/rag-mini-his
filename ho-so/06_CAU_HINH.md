# 06. Cấu hình và cách thay một bộ phận

Mọi cấu hình nằm trong **một file** `config.yaml` ở thư mục gốc. File có hai chế độ: `demo` chạy ngay không cần model, `real` dùng Ollama.

## 1. Luồng xử lý

```mermaid
flowchart LR
  T[Tài liệu] -->|make build| K[Kho tri thức<br/>một file jsonl]
  Q[Câu hỏi] --> R[Tìm kiếm<br/>src/retrieval]
  K --> R --> L[Trả lời<br/>src/generation] --> C[Kiểm tra trích dẫn] --> A[Trả lời hoặc từ chối]
```

## 2. Muốn đổi gì thì sửa ở đâu

| Muốn | Sửa | Chạy lại |
|---|---|---|
| Đổi LLM, ví dụ sang Gemma | `config.yaml` → `modes.real.generation.model` | `ollama pull …`, `make run MODE=real` |
| Đổi embedding | `config.yaml` → `modes.real.retrieval.dense` | `make calibrate MODE=real` |
| Trợ lý từ chối nhiều quá hoặc ít quá | `config.yaml` → `threshold`, số nhỏ thì ít từ chối hơn | `make eval` |
| Tắt thử một bước tìm kiếm | `config.yaml` → `retrieval.<bước>.enabled: false` | `make eval` |
| Cắt đoạn khác đi | `config.yaml` → `chunking` | `make build` |
| Sửa câu nhắc cho LLM, câu từ chối | `src/generation/texts.py` | `make test` |
| Thêm tài liệu đơn vị hoặc văn bản pháp quy | Trang **Nguồn tài liệu** (`/nguon`): chọn thư mục, xem lại, duyệt, bấm Áp dụng | Không |
| Nhận dạng chữ cho PDF ảnh quét: bật, tắt, ngôn ngữ, ngưỡng tin cậy | `config.yaml` → `ocr`; cần `brew install tesseract tesseract-lang` (ADR-0008) | Nhập lại file trên trang Nguồn tài liệu |
| Sửa ngày hiệu lực, hạn dùng, văn bản thay thế | Trang Nguồn tài liệu, hoặc mở `data/registry/nguon.csv` bằng Excel | Bấm Áp dụng, hoặc `make build` |
| Thêm một đơn vị, một HIS khác | `config.yaml` → `don_vi`; HIS mới gọi `POST /api/v1/ask` với khóa `TRO_LY_KHOA_<ĐƠN VỊ>` (`ho-so/09_API.md` mục 4) | `make khoa`, khởi động lại |
| Đổi khóa của một HIS | Xóa dòng `TRO_LY_KHOA_…` trong `.env` (không commit) | `make khoa`, khởi động lại cả hai |
| Đổi cổng hoặc địa chỉ trợ lý | `Makefile` → `PORT_TRO_LY` và `config.yaml` → `tich_hop.tro_ly_url`, hai chỗ phải khớp | `make run` |
| Mini-HIS dùng bộ tài liệu khác | `config.yaml` → `tich_hop.his_don_vi` | Khởi động lại |
| Sửa HDSD | `docs/hdsd_sim/HDSD_Mini-HIS.md` | `make build`, `make test` |
| Đổi người ký, thứ tự ký | `docs/bo_tai_lieu/quy_trinh_ky.csv` và bảng tương ứng trong `BO_1_….md` | `make build`, `make test` |
| Có quyết định XML mới | `docs/bo_tai_lieu/truong_xml.csv` và bảng tương ứng trong `BO_2_….md` | `make build`, `make test` |
| Đo riêng hai bộ tài liệu mới | Không cần sửa | `make eval SPLIT=bo_tai_lieu` |
| Bật, tắt quy tắc báo lỗi | Trên phần mềm: Danh mục và cấu hình | Không |
| Thêm quy tắc báo lỗi | `minihis/rules.py`, thêm quy trình trong HDSD | `make test` |
| Thay hẳn bộ sinh câu trả lời | Thêm một lớp trong `src/generation/llm.py`, đăng ký ở `make_llm` | `make test` |
| Đổi phạm vi | `ho-so/01_PHAM_VI.md` | `make pham-vi` |

## 3. Quy ước khi làm bằng AI (vibe code)

1. Mỗi lần chỉ giao một chức năng, nêu mã: *"Làm CN-CL-01 theo ho-so/02_YEU_CAU.md, viết test cho TC-CL-01.1 đến 01.3, cập nhật HDSD."*
2. Yêu cầu AI chạy `make test` trước khi báo xong.
3. Đạt thì commit ngay. Hỏng thì quay về commit trước, không vá chồng lên.
4. Không để AI thêm thư viện, dịch vụ hay file cấu hình thứ hai khi chưa hỏi.
