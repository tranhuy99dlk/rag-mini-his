# Dùng hằng ngày: make run | make test | make pham-vi
# Thêm MODE=real để chạy với model thật (Ollama). Mọi cấu hình nằm ở config.yaml.
PORT ?= 8000
SPLIT ?= dev
OFF = HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 $(if $(MODE),MODE=$(MODE))
PY = $(OFF) uv run --no-sync python

.PHONY: setup models build run test pham-vi pham-vi-chot eval ablation calibrate answers online reset import-vb health

setup:            ## cài thư viện, một lần, cần mạng
	uv sync
models:           ## tải model thật, một lần, cần mạng
	./scripts/setup_models.sh
build:            ## nạp lại kho tri thức sau khi đổi tài liệu, văn bản, cách cắt đoạn
	./scripts/build_hdsd_pdf.sh
	$(PY) -m src.ingest.run $(if $(DV),--don-vi $(DV))
run:              ## mở http://127.0.0.1:8000
	$(OFF) uv run --no-sync uvicorn src.api.main:app --host 127.0.0.1 --port $(PORT)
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
online:           ## thời gian, tỷ lệ đạt, SUS từ thử nghiệm khả dụng
	$(PY) -m src.eval.online
reset:            ## sinh lại dữ liệu Mini-HIS, giữ dữ liệu nghiên cứu
	$(PY) -m minihis.seed
import-vb:        ## make import-vb VB="/đường/dẫn/VB"
	./scripts/import_vb.sh "$(VB)"
health:
	curl -s http://127.0.0.1:$(PORT)/api/health
