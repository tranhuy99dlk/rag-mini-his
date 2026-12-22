# ADR-0008: Đọc Excel và PDF ảnh quét trên trang Nguồn tài liệu

**Trạng thái:** Đã duyệt 22/12/2026 · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
Học viên yêu cầu ngày 22/12/2026: trang `/nguon` đọc được cả Excel và PDF ảnh quét. Bệnh viện thường có danh mục dịch vụ kỹ thuật, bảng giá, testcase ở dạng Excel. Một số văn bản cũ chỉ còn bản quét. Bản 0.4.0 đọc .docx, .pdf có chữ, .md, .txt. Gặp PDF quét thì báo lỗi (ADR-0007, `src/ingest/don_vi.py`).

Dữ kiện đã kiểm:
- `pdfplumber` đã kéo theo `pypdfium2`, dùng được để chuyển trang PDF thành ảnh. Không cần thêm thư viện cho bước này.
- `openpyxl` có trong SPEC mục 5 nhưng chưa có trong `pyproject.toml`.
- Máy phát triển chưa cài công cụ nhận dạng chữ nào.

## Quyết định
1. **Excel:** thêm `openpyxl` (giấy phép MIT). Chỉ đọc `.xlsx`. File `.xls` cũ bị báo "lưu lại thành .xlsx". Lúc làm, máy chưa cài LibreOffice nên không tự chuyển (sửa lúc làm, 22/12/2026). Mỗi sheet là một mục. Dòng tiêu đề được lặp lại cho từng nhóm dòng để mỗi đoạn tự hiểu được. Trích dẫn ghi tên sheet và số dòng, ví dụ `[DM.DVKT.01 – Sheet Danh mục DVKT, dòng 2–3]`.
2. **PDF ảnh quét:** dùng Tesseract 5 với gói tiếng Việt `vie` (Apache-2.0), cài ngoài bằng Homebrew giống pandoc và LibreOffice. Phần mềm gọi Tesseract bằng `subprocess`, không thêm thư viện Python. Trang được chuyển thành ảnh bằng `pypdfium2`.
3. Chữ nhận dạng **không bao giờ vào kho mà không có người duyệt**. Cột `ghi_chu` của sổ ghi "Chữ nhận dạng từ bản quét (OCR)" và các trang bị bỏ. Trang có độ tin cậy dưới `ocr.min_conf` không được nạp.
   *Sửa lúc làm (22/12/2026):* không dùng `kieu_nap: ocr`, vì `kieu_nap` đang dùng để chọn bộ cắt đoạn (`don_vi`, `hdsd`, `bang_xml`, `than_van`). Phần mềm tự nhận ra bản quét từ chính file PDF mỗi lần cần (`src/ingest/ocr.py: la_ban_quet`), nên sửa tay sổ cũng không bỏ được bước kiểm tra.
4. Văn bản pháp quy chỉ có bản quét: số hiệu, ngày ký, ngày hiệu lực do người kiểm tra ghi vào sổ, phần mềm không gợi ý từ chữ nhận dạng. Khi duyệt, không dùng được ngày chung của cả loạt: phải nhập ngày riêng của văn bản đó. Lý do: nhận dạng sai một chữ số trong ngày hiệu lực là trả lời sai mà vẫn trông đúng (ADR-0001, red team 1).
5. Tham số nằm trong `config.yaml`, mục mới `ocr`: ngôn ngữ, độ phân giải, ngưỡng tin cậy, bật/tắt. Chưa cài Tesseract thì phần mềm báo rõ và bỏ qua file, phần còn lại vẫn chạy.

## Các phương án nhận dạng chữ
| | Tesseract 5 + `vie` (chọn) | EasyOCR | VietOCR + bộ dò chữ | PaddleOCR | OCRmyPDF |
|---|---|---|---|---|---|
| Cài đặt | Homebrew, không thêm thư viện Python | Kéo PyTorch | Kéo PyTorch, phải ghép bộ dò chữ riêng | Kéo PaddlePaddle | Kéo Ghostscript |
| Chạy cục bộ | Có | Có, sau khi tải model một lần | Có, sau khi tải model một lần | Có, sau khi tải model một lần | Có |
| Tiếng Việt có dấu | Khá trên bản quét rõ [cần đo] | Khá [cần đo] | Tốt với dòng chữ đã cắt [cần đo] | Khá [cần đo] | Như Tesseract |
| Giấy phép | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 | MPL-2.0; Ghostscript là AGPL, SPEC mục 5 dặn tránh |
| Cạnh tranh RAM với LLM | Thấp | Cao | Cao | Cao | Thấp |

Giấy phép ghi theo hiểu biết hiện tại, [cần xác minh] trước khi phân phối mã.

## Đánh đổi
Tesseract nhẹ và không cạnh tranh RAM với Qwen 9B trên máy 24 GB, nhưng có thể đọc dấu tiếng Việt kém hơn các model học sâu. Vì vậy cần bước duyệt bắt buộc. Nếu đo thấy tỷ lệ lỗi ký tự quá cao, thử VietOCR rồi ghi ADR mới.

## Hệ quả
- Dễ hơn: nhập được danh mục dịch vụ kỹ thuật dạng Excel, thứ câu hỏi về kê khai dịch vụ kỹ thuật cần tới.
- Khó hơn: thêm một công cụ phải cài trên máy chủ. Người quản lý tốn công duyệt bản quét.
- Câu hỏi về số hiệu vẫn đi qua `guardrails.check_doc_refs`. Chữ nhận dạng sai số hiệu (ví dụ `13O/QĐ-BYT`) sẽ không khớp sổ và bị chặn.

## Việc cần làm
1. [x] Học viên duyệt ADR này và YC-TL-02.8 đến 02.10 (22/12/2026).
2. [ ] Chọn khoảng 10 trang quét mẫu không có dữ liệu người bệnh, đo tỷ lệ lỗi ký tự trước khi bật cho Kho B.
3. [x] Thêm `openpyxl` vào `pyproject.toml`, mục `ocr` vào `config.yaml`, cập nhật `ho-so/06_CAU_HINH.md` (22/12/2026).
4. [x] Viết test TC-TL-02.8 đến 02.11. Fixture tự tạo; Tesseract được thay bằng bảng TSV giả. `test_real_tesseract_reads_vietnamese` chạy Tesseract thật, tự bỏ qua khi máy chưa cài.
5. [x] Cài Tesseract 5.5.6 và gói `vie` trên máy phát triển (22/12/2026); `test_real_tesseract_reads_vietnamese` đạt. Chưa đo tỷ lệ lỗi ký tự trên bản quét thật (việc 2).
