# Dùng hằng ngày: make run | make test | make pham-vi
# Hai chương trình (ADR-0005): Mini-HIS cổng PORT, trợ lý cổng PORT_TRO_LY. PORT_TRO_LY phải khớp tich_hop.tro_ly_url trong config.yaml.
# Thêm MODE=real để chạy với model thật (Ollama). Mọi cấu hình nằm ở config.yaml.
PORT ?= 8000
PORT_TRO_LY ?= 8001
SPLIT ?= dev
OFF = HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 $(if $(MODE),MODE=$(MODE))
PY = $(OFF) uv run --no-sync python
UVICORN = $(OFF) uv run --no-sync uvicorn --host 127.0.0.1

.PHONY: setup models build khoa run run-tro-ly run-his test pham-vi pham-vi-chot eval ablation calibrate answers online reset import-vb health

setup:            ## cài thư viện, một lần, cần mạng
	uv sync
models:           ## tải model thật, một lần, cần mạng
	./scripts/setup_models.sh
build:            ## nạp lại kho tri thức sau khi đổi tài liệu, văn bản, cách cắt đoạn
	./scripts/build_hdsd_pdf.sh
	$(PY) -m src.ingest.run $(if $(DV),--don-vi $(DV))
khoa:             ## tạo khóa API cho từng đơn vị vào .env (không commit); khóa đã có thì giữ
	$(PY) scripts/tao_khoa.py
run: khoa        ## mở cả hai: Mini-HIS http://127.0.0.1:8000, trợ lý http://127.0.0.1:8001/tro-ly
	@echo "Mini-HIS: http://127.0.0.1:$(PORT)   Trợ lý: http://127.0.0.1:$(PORT_TRO_LY)/tro-ly   (Ctrl+C để dừng cả hai)"
	@trap 'kill $$a $$b 2>/dev/null' EXIT INT TERM; \
	$(UVICORN) --port $(PORT_TRO_LY) src.api.main:app & a=$$!; \
	$(UVICORN) --port $(PORT) minihis.main:app & b=$$!; \
	wait
run-tro-ly: khoa ## chỉ chạy trợ lý
	$(UVICORN) --port $(PORT_TRO_LY) src.api.main:app
run-his: khoa    ## chỉ chạy Mini-HIS; trợ lý tắt thì nút trợ lý báo chưa sẵn sàng
	$(UVICORN) --port $(PORT) minihis.main:app
test:             ## kiểm thử tự động, chặn mạng ngoài
	uv run --no-sync ruff check . && $(OFF) uv run --no-sync pytest

pham-vi:          ## phạm vi đã đổi gì, ảnh hưởng tới đâu (chỉ báo, không sửa)
	$(PY) scripts/pham_vi.py
pham-vi-chot:     ## chốt phạm vi hiện tại: make pham-vi-chot LY_DO="..."
	$(PY) scripts/pham_vi.py --chot "$(LY_DO)"

eval:             ## truy xuất, từ chối, bẫy hiệu lực
	$(PY) -m src.eval.offline --split $(SPLIT)
ablation:         ## so sánh 6 cấu hình
	$(PY) -m src.eval.offline --split $(SPLIT) --ablation
calibrate:        ## đề xuất ngưỡng từ chối
	$(PY) -m src.eval.calibrate
answers:          ## phiếu CSV cho hai người chấm
	$(PY) -m src.eval.offline --split $(SPLIT) --answers
online:           ## thời gian, tỷ lệ đạt, SUS từ thử nghiệm khả dụng (Mini-HIS xuất CSV, bộ đánh giá đọc CSV)
	$(PY) -m minihis.study
	$(PY) -m src.eval.online
reset:            ## sinh lại dữ liệu Mini-HIS, giữ dữ liệu nghiên cứu
	$(PY) -m minihis.seed
import-vb:        ## make import-vb VB="/đường/dẫn/VB"
	./scripts/import_vb.sh "$(VB)"
health:
	curl -s http://127.0.0.1:$(PORT_TRO_LY)/api/health
