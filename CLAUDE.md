# CLAUDE.md – Đề án: Trợ lý tri thức AI (RAG) cục bộ + Mini-HIS

Trợ lý RAG tiếng Việt chạy cục bộ. Trợ lý tra cứu (A) thao tác phần mềm HIS từ HDSD và (B) quy định Bộ Y tế – BHYT còn hiệu lực.

Mini-HIS là HIS phòng khám **cơ bản**, chạy cục bộ, chỉ dùng dữ liệu tổng hợp. Mục đích duy nhất của Mini-HIS là làm môi trường kiểm định trợ lý RAG. Trợ lý (`src/`) và Mini-HIS (`minihis/`) là **hai phần riêng, ghép qua API** (`ho-so/09_API.md`); không thêm chỗ gọi chéo mới giữa hai thư mục. Phạm vi chức năng lấy theo danh sách chức năng Home&Clinic.

## Đọc trước khi code
1. `docs/NGUYEN_TAC_DU_AN.md` – nguyên tắc bắt buộc, ưu tiên cao nhất.
2. `ho-so/01_PHAM_VI.md` – nơi duy nhất quyết định phạm vi; `ho-so/02_YEU_CAU.md` cho chức năng đang làm.
3. `docs/SPEC_CODE_DU_AN.md` – đặc tả kỹ thuật. Đọc mục 0.1 và mục 3. Chỗ nào nói về phạm vi mà khác `ho-so/` thì `ho-so/` đúng.
4. `docs/bo_tai_lieu/` – Bộ 1 (ký điện tử) và Bộ 2 (kiểm tra XML). `quy_trinh_ky.csv` và `truong_xml.csv` là nguồn duy nhất cho thứ tự ký và trường XML; phần mềm đọc từ đó, không chép vào mã nguồn.
5. `docs/decisions/` – các quyết định đã chốt.

## Khi phạm vi thay đổi
1. Đầu phiên chạy `make pham-vi`. Có thay đổi thì liệt kê cho học viên trước khi làm việc khác.
2. Cập nhật tài liệu trong `ho-so/` trước, chờ học viên duyệt, rồi mới sửa code.
3. Chỉ làm chức năng có trạng thái `làm`. Không tự thêm chức năng, màn hình, thư viện hay file cấu hình.
4. Làm xong một chức năng: đổi Đợt thành 0, viết HDSD, đổi cột "Tự động" trong `05_TESTCASE.md`, chạy `make test`.
5. Chỉ học viên quyết định chốt (`make pham-vi-chot`).

## Không được vi phạm

**CSDL HIS AIO thật (DataGrip/MCP)**
- Chỉ để tham khảo, không bắt buộc dùng; chỉ SELECT. Đầu phiên chạy `SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;`.
- Được đọc: `information_schema`, `pg_catalog`, `pg_stat_user_tables`, số đếm tổng hợp.
- Cấm: ghi bất cứ gì vào database; đọc dòng dữ liệu người bệnh, nhân viên, hồ sơ, tài chính; dùng làm nguồn dữ liệu hay nguồn thiết kế schema cho Mini-HIS.

**Tài liệu Home&Clinic (VNPT) và HIS AIO (DTMed)**
- Học viên xác nhận ngày 22/12/2026 đã được phép dùng nội dung. Số văn bản cho phép ghi ở `ho-so/nguon/README.md`.
- Được đọc để viết yêu cầu, quy trình. Viết lại bằng lời riêng và ghi nguồn; không chép giao diện, thiết kế dữ liệu, mã nguồn.
- File gốc chỉ để ở `ho-so/nguon/` (không commit). Không nạp tài liệu Home&Clinic vào kho tri thức của trợ lý.

**Mini-HIS**
- Schema `sim_*` và giao diện tự thiết kế; chỉ dùng dữ liệu tổng hợp.
- Ký là mô phỏng (ADR-0006): không nạp ảnh chữ ký, số giấy phép hành nghề của người thật; không gọi là "ký số".
- Mỗi quy tắc nghiệp vụ có `source_ref`. Quy tắc BHYT phải khớp một chunk trong Kho B.
- Đổi giao diện thì cập nhật HDSD Mini-HIS (`docs/hdsd_sim/`), chạy test so khớp và tăng `kb_version`.

**Trợ lý RAG**
- Chạy cục bộ 100%: không gọi mạng ra ngoài, không dùng CDN, model chạy offline (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`).
- Không có dữ liệu người bệnh trong kho tri thức, log, fixture hay commit.
- Không truy cập CSDL của HIS. Gói tin từ HIS chỉ nhận trường trong danh sách ở `ho-so/09_API.md`, không có danh tính.
- Nguồn tài liệu quản lý trên trang `/nguon`, sổ là `data/registry/nguon.csv` (ADR-0007). Không thêm cách nạp thứ hai. File nhập từ web nằm ở `data/nguon/`, không commit.
- Không ghi tên bệnh viện nào trong mã nguồn, tài liệu, câu hỏi kiểm thử hay commit. Bộ quy trình EMR là "quy trình mẫu".
- Không rõ thì trả lời không biết. Không nới ngưỡng để trợ lý trả lời nhiều hơn khi chưa đo tỷ lệ từ chối đúng.
- Không có trích dẫn hợp lệ thì trả câu từ chối chuẩn. Câu từ chối và disclaimer BHYT dùng nguyên văn NGUYEN_TAC 6.2 và 6.3.
- Lọc hiệu lực văn bản Kho B chạy trước rerank.
- Kho A tách theo đơn vị (`don_vi` trong `config.yaml`): `sim` là Mini-HIS, `bv` là bệnh viện. Không trộn hai profile trong một lần đánh giá.

**Quy trình**
- Không hard-code tham số; dùng một file `config.yaml`. Đổi model, tham số hay cách chunking thì ghi ADR vào `docs/decisions/`.
- Không commit `data/raw/`, `data/nguon/`, `docs/private/`, `.env`.
- Kho C (`data/benchmark/`) không bao giờ được index. Chỉ tinh chỉnh trên dev; tập test đã khóa bằng hash.
- Chưa chắc về nghiệp vụ hay nội dung quy định: **dừng và hỏi**, không đoán.
- Chỉ sang đợt sau khi mọi chức năng của đợt hiện tại đã đạt testcase.

## Môi trường
- macOS (Apple Silicon, 24 GB), Python 3.12 + `uv`, Ollama chạy native. Không dùng Docker hay PostgreSQL (ADR-0001).
- `config.yaml` có hai chế độ: `demo` (chạy thử, không cần model) và `real` (Ollama). **Không lấy số liệu của demo làm kết quả đề án.** Bảng "muốn đổi gì thì sửa ở đâu": `ho-so/06_CAU_HINH.md`.

## Lệnh
```
make setup | make models | make build | make run [MODE=real] | make test
make pham-vi | make pham-vi-chot LY_DO="…"
make eval | make ablation | make calibrate | make answers | make online | make reset
```

## Quy ước
- Định dạng và lint: `ruff`. Kiểm thử: `pytest`, có `pytest-socket` để chặn mạng.
- Mỗi module có test tương ứng trong `tests/`. Fixture chỉ dùng tài liệu mẫu tự viết.
- Log không chứa danh tính người dùng hay người bệnh; câu hỏi chỉ lưu bản đã lọc PII.
- Báo cáo đánh giá nằm ở `reports/`. Trước khi lấy số liệu chính thức phải lưu kèm `/api/health` (phiên bản cấu hình, kho, digest model).
- Commit nhỏ, mô tả bằng tiếng Việt; gắn tag khi xong mỗi milestone (`m0`, `m1`, …).
