# ADR-0004: Kho hồ sơ quyết định phạm vi, một file cấu hình

**Trạng thái:** Đề xuất · **Ngày:** 22/12/2026 · **Người quyết định:** Học viên

## Bối cảnh
Dự án đổi tên thành Mini-HIS. Học viên làm bằng AI (vibe code), hay đổi phạm vi, và cần thay từng bộ phận dễ dàng. Trước đó phạm vi nằm rải ở SPEC, README, CLAUDE.md; cấu hình nằm ở 8 file YAML kế thừa lẫn nhau.

## Quyết định
1. `ho-so/01_PHAM_VI.md` là nơi duy nhất quyết định phạm vi. Mỗi chức năng có mã, và mã đó xuất hiện trong yêu cầu, testcase, dữ liệu.
2. `make pham-vi` so với lần chốt trước và liệt kê chỗ bị ảnh hưởng. Lệnh không tự sửa.
3. Một file `config.yaml` với hai chế độ `demo` và `real`.

## Các phương án
| | Markdown + lệnh kiểm tra (chọn) | Công cụ quản lý yêu cầu (Jira, Notion) | Để AI tự cập nhật mọi thứ khi phạm vi đổi |
|---|---|---|---|
| Độ phức tạp | Thấp | Trung bình | Thấp lúc đầu |
| Chi phí | Không | Có thể tốn phí, dữ liệu ra ngoài | Tốn công dò lỗi |
| Mở rộng | Đủ cho một người | Nhiều người | Kém, khó kiểm soát |
| Mức quen thuộc | Cao | Cao | Cao |

## Đánh đổi
Lệnh chỉ báo nên người dùng vẫn phải duyệt từng thay đổi. Đổi lại, một dòng sửa nhầm trong bảng phạm vi không thể làm hỏng mã nguồn.

## Hệ quả
- Đổi bảng phạm vi mà quên tài liệu thì `make test` báo lỗi.
- Lệnh chỉ dò theo mã, tên màn hình, số quy trình. Đoạn văn nói về chức năng mà không ghi mã sẽ bị sót.
- SPEC giữ vai trò đặc tả kỹ thuật. Chỗ nào nói về phạm vi mà khác `ho-so/` thì `ho-so/` đúng.

## Việc cần làm
1. [ ] Học viên duyệt `ho-so/01_PHAM_VI.md`.
2. [ ] Bổ sung số văn bản cho phép dùng tài liệu VNPT, DTMed.
