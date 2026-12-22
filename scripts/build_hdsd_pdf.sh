#!/bin/sh
# Dựng lại docx + pdf của HDSD Mini-HIS và hai bộ tài liệu để có số trang cho trích dẫn. Cần pandoc và LibreOffice.
set -e
cd "$(dirname "$0")/../docs"
SOFFICE=$(command -v soffice || echo /Applications/LibreOffice.app/Contents/MacOS/soffice)
for f in hdsd_sim/*.md bo_tai_lieu/BO_*.md; do
  b="${f%.md}"
  pandoc "$f" -o "$b.docx"
  "$SOFFICE" --headless --convert-to pdf --outdir "$(dirname "$f")" "$b.docx" >/dev/null
  echo "Đã dựng $b.docx, $b.pdf"
done
