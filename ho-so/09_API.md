# 09. API giữa trợ lý và HIS

Trạng thái: **học viên duyệt 22/12/2026, đã có mã nguồn** (`src/api/main.py`, `src/api/schemas.py`, `src/api/khoa.py`, `minihis/main.py`, `minihis/ket_noi.py`). Kiểm thử: `tests/test_tich_hop.py`. Mini-HIS chưa có ký điện tử (đợt 2), nên hiện chỉ gửi màn hình và vai trò, chưa gửi `record`.

## 1. Cách ghép

```mermaid
flowchart LR
  subgraph HIS1[Mini-HIS, cổng 8000]
    U1[Màn hình] --> C1[Đầu nối trợ lý]
  end
  subgraph HIS2[HIS khác]
    C2[Đầu nối trợ lý]
  end
  C1 -- khóa mini-his --> API
  C2 -- khóa his-khac --> API
  subgraph RAG[Trợ lý RAG, cổng 8001]
    API[API v1] --> K1[(Kho mini-his)]
    API --> K2[(Kho his-khac)]
    API --> KB[(Kho B: pháp quy, dùng chung)]
  end
```

- HIS gọi trợ lý. **Trợ lý không bao giờ gọi ngược vào HIS** và không biết CSDL của HIS.
- Trình duyệt chỉ nói chuyện với HIS của mình; khóa nằm ở máy chủ HIS, không nằm trong trang web.
- Trợ lý tắt thì HIS vẫn chạy.

## 2. Phía trợ lý cung cấp

Mọi lời gọi có `X-API-Key`. Khóa xác định HIS nào, dùng kho tài liệu nào.

| Đường dẫn | Việc |
|---|---|
| `POST /api/v1/ask` | Hỏi, có thể kèm tình trạng hồ sơ |
| `GET /api/v1/source/{chunk_id}` | Mở đoạn gốc của trích dẫn |
| `POST /api/v1/feedback` | Hữu ích, không hữu ích, sai |
| `GET /api/v1/health` | Phiên bản kho, model |

### Gửi

```json
{
  "question": "Hồ sơ này còn thiếu chữ ký của ai?",
  "as_of_date": "2026-12-22",
  "context": {
    "screen": "SIM-BA-02",
    "screen_path": "Bệnh án điện tử > Tổng hợp hồ sơ",
    "role": "dieu_duong_hanh_chinh",
    "record": {
      "ref": "a91f",
      "status": "cho_du_chu_ky",
      "forms": [
        {"form": "NT-01", "need": 1, "signed": 1},
        {"form": "NT-08", "need": 2, "signed": 1, "submitted_by_role": "bac_si",
         "submitted_at": "2026-12-22T09:40", "next_role": "dai_dien_don_vi"}
      ],
      "xml_errors": [{"code": "XM-07"}]
    }
  }
}
```

### Nhận

```json
{
  "log_id": "…",
  "question": "câu hỏi đã che thông tin cá nhân",
  "refused": false,
  "route": "A",
  "as_of_date": "2026-12-22",
  "record_summary": {"forms_done": 1, "forms_total": 2, "signed": 2, "need": 3,
                     "waiting": [{"form": "NT-08", "next_role": "dai_dien_don_vi"}], "xml_errors": ["XM-07"]},
  "answer": "…",
  "citations": [{"id": "A1", "label": "[… Mục QT-KS-4.2, tr. 10]", "chunk_id": "A:…"}],
  "disclaimer": "",
  "warnings": [],
  "kb_version": "…",
  "latency_ms": 120
}
```

Không gửi `context.record` thì `record_summary` là `null`. Các trường mã (`role`, `next_role`, `ref`, `form`, `code`, `status`) chỉ nhận ký tự của mã, nên không nhét được họ tên vào. `signed` lớn hơn `need` cũng bị 422.

`record_summary` do chương trình cộng từ gói tin, LLM không được tự đếm. `answer` vẫn phải có trích dẫn từ tài liệu, đúng nguyên tắc P3.

### Lỗi

| Mã | Khi nào | HIS nên làm |
|---|---|---|
| 401 | Thiếu hoặc sai khóa | Báo quản trị |
| 422 | Gói tin có trường ngoài danh sách, hoặc chữ tự do trong trường mã | Sửa đầu nối, đây là chốt chặn lộ dữ liệu |
| 503 | Model chưa chạy | Hiện "Trợ lý chưa sẵn sàng", không chặn công việc |

## 3. Dữ liệu được phép và không được phép

| Được gửi | Không được gửi |
|---|---|
| Mã phiếu, số chữ ký, **vai trò**, mốc giờ, mã lỗi, tên trường XML, mã tạm của hồ sơ | Họ tên, ngày sinh, số thẻ, số định danh, điện thoại, địa chỉ, chẩn đoán, kết quả, tên thuốc, họ tên nhân viên, ảnh chữ ký |

Muốn hiện **tên** người ký tiếp theo thì HIS tự ghép tên vào sau khi nhận câu trả lời, từ `next_role` và mã tạm. Tên không đi qua trợ lý.

Trường lạ bị từ chối 422 thay vì bỏ qua, để đầu nối viết sai lộ ra ngay khi thử.

## 4. Thêm một HIS khác

1. Thêm một dòng ở mục `don_vi` trong `config.yaml`, khởi động lại.
2. Vào trang Nguồn tài liệu, chọn đơn vị đó, nhập thư mục tài liệu, duyệt, bấm Áp dụng. Không cần viết lại theo khuôn riêng.
3. Có ký điện tử thì kèm `quy_trinh_ky.csv` của đơn vị.
4. HIS viết đầu nối gọi `POST /api/v1/ask`. Không gửi `context` cũng dùng được, khi đó trợ lý chỉ trả lời câu hỏi chung.

Kho B dùng chung cho mọi HIS. Kho A tách riêng, không trộn trong một lần đánh giá.

## 5. Chỗ dính nhau đã gỡ ở đợt 1

| Chỗ | Cách gỡ |
|---|---|
| `src/api/main.py` nhúng `minihis.web`, `minihis.study` | Tách thành hai chương trình; `make run` mở cả hai |
| `/api/ask` đọc cookie nhiệm vụ của phần thử nghiệm | Mini-HIS tự chặn trước khi gọi trợ lý |
| `/api/ask` ghi sự kiện vào CSDL Mini-HIS | Mini-HIS tự ghi khi nhận câu trả lời |
| `assistant.js` gọi thẳng trợ lý | Gọi Mini-HIS, Mini-HIS gọi tiếp |
| Trang `/tro-ly` nằm trong thư mục giao diện Mini-HIS | Chuyển sang trợ lý. Trang `/nguon` đã tách riêng |
| `src/eval/online.py` đọc thẳng CSDL Mini-HIS (`minihis.db`) | Đọc file CSV mà Mini-HIS xuất ở `/thu-nghiem/xuat/…` (bổ sung 22/12/2026) |
| `minihis/web.py` dùng `src.common.pii.scrub` cho yêu cầu hỗ trợ | Chiều Mini-HIS → trợ lý, không vi phạm YC-TH-01.1. Giữ nguyên, xem mục 7 (bổ sung 22/12/2026) |

## 6. Thư mục sau khi tách (đã làm 22/12/2026)

Giữ hai thư mục gốc `src/` và `minihis/`, không đổi tên module để test và lệnh `make` cũ vẫn chạy.

```
src/                    Trợ lý RAG, cổng 8001. Không import minihis
  api/main.py           API v1 (mục 2), /nguon, /tro-ly, /api/health
  api/schemas.py        gói tin gửi và nhận; danh sách trường được phép, trường lạ trả 422
  api/khoa.py           khóa → đơn vị (Kho A), kiểm tra X-API-Key; đọc .env không cần thư viện
  api/nguon.py, store.py
  ingest/ retrieval/ generation/ eval/ common/   (giữ nguyên)
app/                    giao diện của trợ lý: nguon.html, tro_ly.html, static/
minihis/                Mini-HIS, cổng 8000
  main.py               chương trình FastAPI riêng của Mini-HIS
  ket_noi.py            đầu nối: gọi /api/v1/ask bằng khóa giữ ở máy chủ, dựng gói tin không danh tính
  web.py study.py db.py rules.py seed.py   (giữ nguyên)
  templates/ static/    assistant.js chuyển về đây, gọi Mini-HIS chứ không gọi thẳng trợ lý
tests/test_tich_hop.py  khóa, 422, record_summary, chép trợ lý sang thư mục không có minihis/ vẫn chạy
scripts/tao_khoa.py     make khoa: tạo khóa cho từng đơn vị vào .env, khóa đã có thì giữ
```

`make run` mở cả hai. `make run-tro-ly` và `make run-his` chạy riêng từng chương trình. Trợ lý vẫn giữ `/api/ask`, `/api/source`, `/api/feedback` không khóa cho trang `/tro-ly` của chính nó; HIS chỉ dùng `/api/v1`.

## 7. Đã chốt (học viên duyệt 22/12/2026)

| # | Câu hỏi | Đã chốt |
|---|---|---|
| 1 | Khóa API để ở đâu | `.env` (đã nằm trong `.gitignore`): mỗi đơn vị một biến `TRO_LY_KHOA_<DON_VI>`. `config.yaml` chỉ ghi địa chỉ trợ lý, không ghi khóa |
| 2 | `/api/ask` cũ còn giữ không | Giữ đến hết đợt 1 để thử nghiệm khả dụng không gián đoạn, rồi bỏ |
| 3 | Lọc thông tin cá nhân ở Mini-HIS | Dùng chung `src.common.pii` như hiện nay. Khi tách thành hai kho mã thì chép sang |
