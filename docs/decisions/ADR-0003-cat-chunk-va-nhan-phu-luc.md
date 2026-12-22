# ADR-0003: Cách cắt đoạn Kho A và nhãn trích dẫn cho phụ lục

**Trạng thái:** Đề xuất · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
- NGUYEN_TAC 3.1 yêu cầu 300–500 từ mỗi đoạn. Một quy trình HDSD Mini-HIS chỉ dài trung vị 103 từ.
- NGUYEN_TAC 6.1 quy định nhãn Kho B dạng `[số văn bản – Điều, Khoản]`. QĐ 130 và nhiều mẫu giấy nằm ở bảng, phụ lục, không có Điều.

## Quyết định
1. Mặc định `merge`: gộp các quy trình liền kề cùng phần cho đủ 300 từ, không cắt giữa chuỗi bước. Nhãn liệt kê mọi quy trình trong đoạn.
2. Nhãn phụ lục: `[130/QĐ-BYT – Bảng 1, chỉ tiêu 19]`, `[25/2025/TT-BYT – Phụ lục II, Mẫu số 07]`.

## Số đo chạy thử (KHÔNG phải kết quả đề án)
Cấu hình LSA + xếp hạng từ vựng, 77 câu do AI soạn nháp:

| | merge (21 đoạn) | per_qt (58 đoạn) |
|---|---|---|
| Recall@5 tất cả | 96,1% | 94,8% |
| MRR | 0,844 | 0,789 |
| Từ chối nhầm câu thao tác | 20,0% | 28,6% |

`merge` có lợi thế sẵn: ít đoạn hơn nên dễ lọt top 5 hơn. Vì vậy số này không chứng minh `merge` tốt hơn cho người đọc.

## Đánh đổi
`merge` cho trích dẫn kém chính xác: nhãn gồm 3–4 quy trình, người đọc phải tự tìm. `per_qt` trích đúng một quy trình nhưng trái NGUYEN_TAC 3.1.

## Hệ quả
Phần mềm chọn đúng quy trình trong đoạn gộp trước khi lấy căn cứ (`best_section`), để không lấy nhầm căn cứ của quy trình bên cạnh.

## Việc cần làm
1. [ ] Chạy lại so sánh với bge-m3 và cross-encoder.
2. [ ] Học viên chọn: giữ `merge`, hoặc sửa NGUYEN_TAC 3.1 để dùng `per_qt`.
