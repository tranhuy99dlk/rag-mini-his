# 09. API giữa trợ lý và HIS

Trạng thái: **đề xuất, chờ học viên duyệt**. Đã có: chọn đơn vị khi hỏi (`don_vi`), mỗi đơn vị một kho. Chưa có: khóa cho từng HIS, gửi kèm tình trạng hồ sơ, tách thành hai chương trình.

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
  "refused": false,
  "record_summary": {"forms_done": 1, "forms_total": 2, "signed": 2, "need": 3,
                     "waiting": [{"form": "NT-08", "next_role": "dai_dien_don_vi"}]},
  "answer": "…",
  "citations": [{"id": "A1", "label": "[… Mục QT-KS-4.2, tr. 10]", "chunk_id": "A:…"}],
  "disclaimer": "",
  "warnings": [],
  "kb_version": "…"
}
```

`record_summary` do chương trình cộng từ gói tin, LLM không được tự đếm. `answer` vẫn phải có trích dẫn từ tài liệu, đúng nguyên tắc P3.

### Lỗi

| Mã | Khi nào | HIS nên làm |
|---|---|---|
| 401 | Thiếu hoặc sai khóa | Báo quản trị |
| 422 | Gói tin có trường ngoài danh sách | Sửa đầu nối, đây là chốt chặn lộ dữ liệu |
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

## 5. Chỗ đang dính nhau, phải gỡ ở đợt 1

| Chỗ | Cách gỡ |
|---|---|
| `src/api/main.py` nhúng `minihis.web`, `minihis.study` | Tách thành hai chương trình; `make run` mở cả hai |
| `/api/ask` đọc cookie nhiệm vụ của phần thử nghiệm | Mini-HIS tự chặn trước khi gọi trợ lý |
| `/api/ask` ghi sự kiện vào CSDL Mini-HIS | Mini-HIS tự ghi khi nhận câu trả lời |
| `assistant.js` gọi thẳng trợ lý | Gọi Mini-HIS, Mini-HIS gọi tiếp |
| Trang `/tro-ly` nằm trong thư mục giao diện Mini-HIS | Chuyển sang trợ lý. Trang `/nguon` đã tách riêng |
