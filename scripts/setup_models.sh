#!/bin/sh
# Tải model một lần. Sau bước này hệ thống chạy không cần Internet.
set -e
cd "$(dirname "$0")/.."
command -v ollama >/dev/null || { echo "Chưa có Ollama. Cài từ https://ollama.com rồi chạy lại."; exit 1; }
ollama pull qwen3.5:9b
ollama pull bge-m3
uv sync --extra models
uv run --no-sync python -c "from sentence_transformers import CrossEncoder; CrossEncoder('BAAI/bge-reranker-v2-m3'); print('Đã tải reranker')"
echo "Xong. Tiếp theo: make build MODE=real, rồi make calibrate MODE=real"
