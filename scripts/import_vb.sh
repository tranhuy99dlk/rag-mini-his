#!/bin/sh
# Chuyển văn bản .doc GỐC sang .docx vào data/raw/kho_b. Không dùng bản .docx tự chuyển sẵn: bảng và phụ lục bị vỡ.
set -e
[ -d "$1" ] || { echo "Cách dùng: make import-vb VB=\"/đường/dẫn/thư mục VB\""; exit 1; }
OUT="$(cd "$(dirname "$0")/.." && pwd)/data/raw/kho_b"
SOFFICE=$(command -v soffice || echo /Applications/LibreOffice.app/Contents/MacOS/soffice)
mkdir -p "$OUT"
find "$1" -type f -iname '*.doc' | while IFS= read -r f; do
  t="$OUT/$(basename "${f%.*}").docx"
  [ -f "$t" ] && { echo "đã có: $(basename "$t")"; continue; }
  "$SOFFICE" --headless --convert-to docx --outdir "$OUT" "$f" >/dev/null 2>&1 && echo "đã chuyển: $(basename "$f")" || echo "LỖI: $f"
done
echo "Mở trang /nguon, chọn thư mục data/raw/kho_b để nhập và duyệt."
