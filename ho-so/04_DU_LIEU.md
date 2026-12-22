# 04. Mô hình dữ liệu

CSDL là một file SQLite. Bảng Mini-HIS có tiền tố `sim_`. Cấu trúc đầy đủ của phần đã có nằm ở `minihis/db.py`; file này chỉ ghi phần cần biết khi đổi phạm vi.

## 1. Phần đã có

| Nhóm | Bảng | Thuộc chức năng |
|---|---|---|
| Người bệnh, thẻ | `sim_patient`, `sim_insurance_card`, `sim_benefit_code` | CN-TD-01, CN-TD-02 |
| Hẹn | `sim_appointment` | CN-TD-03 |
| Lượt khám | `sim_encounter`, `sim_diagnosis` | CN-KB-01, CN-KB-02 |
| Chỉ định, đơn thuốc | `sim_service_order`, `sim_order_template`, `sim_prescription_item`, `sim_drug_usage_note` | CN-KB-03, CN-KB-04 |
| Giấy tờ | `sim_referral`, `sim_sick_leave` | CN-KB-05 |
| Viện phí | `sim_receipt` | CN-VP-01, CN-VP-02 |
| Danh mục | `sim_service`, `sim_drug`, `sim_icd10`, `sim_price_frame`, `sim_room`, `sim_user`, `sim_rule` | CN-HT-01 |
| Hỗ trợ, nhật ký | `sim_support_ticket`, `sim_audit_log` | CN-HT-02 |
| Nghiên cứu | `sim_task_event`, `sim_survey` | CN-TL-03 |

## 2. Phần cần thêm (đề xuất của AI, chưa code)

| Đợt | Bảng mới | Trường chính | Chức năng |
|---|---|---|---|
| 1 | `sim_indicator` | service_id, code, name, unit, ref_low, ref_high | CN-CL-02 |
| 1 | `sim_result` | order_id, status, received_at, received_by, sample_ok, reject_reason, entered_by, entered_at, approved_by, approved_at, description, conclusion | CN-CL-01, CN-CL-02 |
| 1 | `sim_result_item` | result_id, indicator_id, value, flag | CN-CL-02 |
| 2 | `sim_signature` | user_id, image_path, image_hash, pin_hash, active, locked_reason, created_at | CN-KY-01 |
| 2 | `sim_form` | encounter_id, form_code (theo `quy_trinh_ky.csv`), ref_id, version, content_hash, status, created_by | CN-KY-02, CN-BA-04 |
| 2 | `sim_sign_step` | form_id, step_no, role, assigned_to, submitted_by, submitted_at, signed_by, signed_at, content_hash, cancelled_at, cancel_reason | CN-KY-02, CN-KY-03 |
| 2 | `sim_rx_send` | encounter_id, rx_code, status, message, sent_at | CN-KB-06 |
| 3 | `sim_record` | patient_id, version, content, status, reopen_reason, approved_by | CN-BA-01, CN-BA-02 |
| 4 | `sim_export` | encounter_id, created_at, created_by, content, errors, valid | CN-XB-01 |
| 5 | `sim_stock_receipt` | source, invoice_no, invoice_date, received_at, created_by | CN-DU-01 |
| 5 | `sim_stock_lot` | receipt_id, drug_id, lot_no, expiry, qty_in, qty_left, cost | CN-DU-01 |
| 5 | `sim_dispense` | encounter_id, lot_id, prescription_item_id, qty, at, by, cancelled | CN-DU-02 |

`sim_form` và `sim_sign_step` dùng chung cho mọi loại phiếu. Thêm một phiếu mới thì thêm dòng trong `quy_trinh_ky.csv`, không thêm bảng.

Đổi ở bảng đã có:
- `sim_user.role` thêm `ky_thuat_vien`, `duyet_ket_qua` (đợt 1), `truong_khoa`, `dai_dien_don_vi`, `lanh_dao` (đợt 2) và `duoc_si` (đợt 5); thêm số giấy phép hành nghề giả lập (đợt 2).
- `sim_encounter` và `sim_service_order`, `sim_prescription_item` thêm **thời điểm có giờ phút** (đợt 1, vì chữ ký cũng cần). Hiện chỉ có `visit_date` là ngày, trong khi NGAY_VAO, NGAY_RA, NGAY_YL trong chuẩn XML gồm 12 ký tự `yyyymmddHHMM`.
- `sim_drug` thêm hàm lượng, mã đường dùng (đợt 4).

## 3. Ánh xạ XML theo QĐ 130 đã sửa đổi đến QĐ 3556 (CN-XB-01)

Kiểu, độ dài, quy tắc của từng trường nằm ở `docs/bo_tai_lieu/truong_xml.csv` (N10). Phần này chỉ ghi trường lấy từ đâu trong Mini-HIS. Số trong ngoặc là số chỉ tiêu theo QĐ 3556; số này khác bảng cũ vì Bảng 1 thêm hai trường. Bảng trường do AI trích, **phải đối chiếu bản gốc trước khi code đợt 4**.

### Bảng 1, tổng hợp

| Trường (chỉ tiêu) | Lấy từ | Tình trạng |
|---|---|---|
| MA_LK (1) | Mã lượt khám | Có |
| MA_BN (3), HO_TEN (4), SO_CCCD (5), GIOI_TINH (7), DIA_CHI (12) | `sim_patient` | Có |
| NGAY_SINH (6) | `sim_patient.dob`, thêm giờ phút theo quy ước của chỉ tiêu | Có |
| MA_THE_BHYT (17), GT_THE_TU (19), GT_THE_DEN (20) | `sim_insurance_card` | Có |
| LY_DO_VV (22), CHAN_DOAN_RV (26), CAN_NANG (62) | `sim_encounter` | Có |
| MA_BENH_CHINH (27), MA_BENH_KT (28) | `sim_diagnosis`; nhiều mã cách nhau bằng dấu chấm phẩy | Có |
| NGAY_VAO (36), NGAY_RA (38), NGAY_TTOAN (45) | Thời điểm đăng ký, kết thúc khám, thu tiền | Thiếu giờ phút |
| KET_QUA_DTRI (42), MA_LOAI_RV (43) | Suy từ xử trí | Phải thêm ô chọn |
| T_THUOC (46), T_TONGCHI_BV (48), T_TONGCHI_BH (49) | Cộng từ Bảng 2, Bảng 3 | Tính được |
| T_BNTT (50), T_BNCCT (52) | Phần ngoài phạm vi và phần cùng chi trả | Phải tách; phần mềm đang gộp vào "người bệnh trả" |
| T_BHTT (53) | T_TONGCHI_BH − T_BNCCT | Tính được |
| MA_LOAI_KCB (58), MA_KHOA (59), MA_CSKCB (60) | Mã giả lập | Chờ QĐ 1804/QĐ-BYT |

### Bảng 2, thuốc

| Trường (chỉ tiêu) | Lấy từ | Tình trạng |
|---|---|---|
| MA_THUOC (3), TEN_THUOC (7), DON_VI_TINH (8) | `sim_drug` | Mã thuốc là mã giả lập |
| HAM_LUONG (9), DUONG_DUNG (10) | `sim_drug` | Thiếu, thêm ở đợt 4 |
| LIEU_DUNG (12), CACH_DUNG (13) | Liều, số lần, số ngày, cách dùng | Có |
| PHAM_VI (16) | `bhyt_covered`: 1 trong phạm vi, 2 ngoài phạm vi | Có |
| SO_LUONG (18), DON_GIA (19), THANH_TIEN_BV (20), THANH_TIEN_BH (21) | `sim_prescription_item` | Có |
| MUC_HUONG (27), T_BNTT (28), T_BNCCT (29), T_BHTT (30) | Mức hưởng giả lập | Tính được |
| MA_BAC_SI (32), NGAY_YL (34) | Người kê, thời điểm kê | Thiếu |

### Bảng 3, dịch vụ

| Trường (chỉ tiêu) | Lấy từ | Tình trạng |
|---|---|---|
| MA_DICH_VU (3), TEN_DICH_VU (9), PHAM_VI (12) | `sim_service` | Mã dịch vụ là mã giả lập |
| SO_LUONG (13), DON_GIA_BV (14), DON_GIA_BH (15) | `sim_service_order` | Có |
| THANH_TIEN_BV (19), THANH_TIEN_BH (20), MUC_HUONG (22) | Tính từ giá và mức hưởng | Tính được |
| MA_BAC_SI (33), NGUOI_THUC_HIEN (34) | Người chỉ định, người thực hiện | Thiếu; có sau đợt 1 |
| NGAY_YL (37), NGAY_TH_YL (38), NGAY_KQ (39) | Thời điểm chỉ định, thực hiện, có kết quả | Thiếu; có sau đợt 1 |

### Bảng 4, cận lâm sàng (sau đợt 1)

| Trường (chỉ tiêu) | Lấy từ |
|---|---|
| MA_DICH_VU (3), MA_CHI_SO (4), TEN_CHI_SO (5), DON_VI_DO (7) | `sim_service`, `sim_indicator` |
| GIA_TRI (6) | `sim_result_item` |
| MO_TA (8), KET_LUAN (9), NGAY_KQ (10), MA_BS_DOC_KQ (11) | `sim_result` |
