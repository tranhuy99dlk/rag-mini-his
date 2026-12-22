"""Quy tắc nghiệp vụ mô phỏng. source_anchor trỏ tới Kho B để câu hỏi lai có căn cứ nhất quán (SPEC 9.6)."""

from __future__ import annotations

import sqlite3
from datetime import date

SW = "Quy tắc phần mềm Mini-HIS"


def _r(
    code: str, description: str, fix: str, screen: str, source_ref: str = SW, source_anchor: str = ""
) -> dict:
    return {
        "code": code,
        "description": description,
        "fix": fix,
        "screen": screen,
        "source_ref": source_ref,
        "source_anchor": source_anchor,
    }


X = "130/QĐ-BYT (bảng chỉ tiêu có đính chính, sửa đổi)"
RULES = [
    _r(
        "BK-01",
        "Chưa có chẩn đoán chính",
        "Vào Khám lâm sàng, thêm mã ICD-10 và tick Chẩn đoán chính.",
        "SIM-VP-02",
        f"{X} – Bảng 1, MA_BENH_CHINH",
        "130/QĐ-BYT|Bảng 1|MA_BENH_CHINH",
    ),
    _r(
        "BK-02",
        "Mã ICD-10 không còn hiệu lực tại ngày khám",
        "Vào Khám lâm sàng, xóa mã cũ và chọn mã còn hiệu lực.",
        "SIM-VP-02",
        f"{X} – Bảng 1, MA_BENH_CHINH",
        "130/QĐ-BYT|Bảng 1|MA_BENH_CHINH",
    ),
    _r(
        "BK-03",
        "Thẻ BHYT hết giá trị sử dụng tại ngày khám nhưng vẫn tính BHYT chi trả",
        "Vào Danh sách tiếp đón, bấm Sửa, cập nhật hạn thẻ hoặc chuyển đối tượng sang Dịch vụ.",
        "SIM-VP-02",
        f"{X} – Bảng 1, GT_THE_DEN",
        "130/QĐ-BYT|Bảng 1|GT_THE_DEN",
    ),
    _r(
        "BK-04",
        "Dịch vụ hoặc thuốc ngoài danh mục BHYT nhưng đang đánh dấu BHYT chi trả",
        "Bỏ tick BHYT chi trả ở Chỉ định dịch vụ hoặc Đơn thuốc. Nếu đã thu tiền phải hủy phiếu thu trước.",
        "SIM-VP-02",
        f"{X} – Bảng 3, PHAM_VI",
        "130/QĐ-BYT|Bảng 3|PHAM_VI",
    ),
    _r(
        "BK-05",
        "Đơn giá khác khung giá còn hiệu lực tại ngày khám",
        "Vào Chỉ định dịch vụ, bấm Cập nhật giá.",
        "SIM-VP-02",
    ),
    _r(
        "BK-06",
        "Đơn mua ngoài nhưng có dòng thuốc đang tính tiền",
        "Vào Đơn thuốc, bỏ tick Tính tiền ở dòng thuốc mua ngoài.",
        "SIM-VP-02",
    ),
    _r("BK-07", "Chưa chọn xử trí", "Vào Khám lâm sàng, chọn Xử trí rồi bấm Kết thúc khám.", "SIM-KB-02"),
    _r(
        "UI-01",
        "Không sửa, xóa được dòng đã thu tiền",
        "Thu ngân hủy phiếu thu ở màn hình Thu tiền, sau đó mới sửa hoặc xóa.",
        "SIM-KB-03",
    ),
    _r(
        "UI-02",
        "Bảng kê đã chốt, không sửa được lượt khám",
        "Vào Kiểm tra bảng kê, bấm Mở chốt.",
        "SIM-VP-02",
    ),
    _r(
        "DT-01",
        "Dòng thuốc thiếu liều mỗi lần, số lần trong ngày hoặc số ngày dùng",
        "Nhập đủ Liều mỗi lần, Số lần/ngày và Số ngày.",
        "SIM-KB-04",
        "26/2025/TT-BYT – Điều 6, Khoản 6",
        "26/2025/TT-BYT|Điều 6|6",
    ),
    _r(
        "DT-02",
        "Số ngày dùng thuốc vượt mức tối đa",
        "Giảm số ngày xuống không quá 30; nếu bệnh thuộc Phụ lục VII thì tick Bệnh thuộc Phụ lục VII (tối đa 90 ngày).",
        "SIM-KB-04",
        "26/2025/TT-BYT – Điều 6, Khoản 8",
        "26/2025/TT-BYT|Điều 6|8",
    ),
    _r(
        "DT-03",
        "Trẻ dưới 72 tháng tuổi chưa có cân nặng",
        "Vào Khám lâm sàng, nhập Cân nặng (kg) rồi kê đơn lại.",
        "SIM-KB-04",
        "26/2025/TT-BYT – Điều 6, Khoản 4",
        "26/2025/TT-BYT|Điều 6|4",
    ),
    _r(
        "NB-01",
        "Số ngày nghỉ hưởng BHXH vượt quá 30 ngày cho một lần cấp",
        "Giảm Số ngày nghỉ xuống không quá 30.",
        "SIM-KB-05",
        "25/2025/TT-BYT – Phụ lục II, Mẫu số 07",
        "25/2025/TT-BYT|Phụ lục II, Mẫu số 07|",
    ),
]


def enabled(c: sqlite3.Connection, code: str) -> bool:
    r = c.execute("SELECT enabled FROM sim_rule WHERE code=?", (code,)).fetchone()
    return bool(r and r[0])


def message(c: sqlite3.Connection, code: str, extra: str = "") -> str:
    r = c.execute("SELECT description,fix FROM sim_rule WHERE code=?", (code,)).fetchone()
    return f"{code}: {r['description']}{' (' + extra + ')' if extra else ''}. Cách xử lý: {r['fix']}"


def frame_price(c: sqlite3.Connection, typ: str, item_id: int, day: str) -> int | None:
    r = c.execute(
        "SELECT price FROM sim_price_frame WHERE item_type=? AND item_id=? AND valid_from<=? AND (valid_to IS NULL OR valid_to>?) ORDER BY valid_from DESC LIMIT 1",
        (typ, item_id, day, day),
    ).fetchone()
    return r[0] if r else None


def age_months(dob: str, day: str) -> int:
    a, b = date.fromisoformat(dob), date.fromisoformat(day)
    return (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)


def check_rx(
    c: sqlite3.Connection,
    enc: sqlite3.Row,
    dob: str,
    dose: str,
    times: int | None,
    days: int | None,
    long_term: bool,
) -> list[tuple[str, str]]:
    out = []
    if enabled(c, "DT-01") and not (dose.strip() and times and days):
        out.append(("DT-01", ""))
    limit = 90 if long_term else 30
    if enabled(c, "DT-02") and days and days > limit:
        out.append(("DT-02", f"{days} ngày, tối đa {limit} ngày"))
    if enabled(c, "DT-03") and age_months(dob, enc["visit_date"]) < 72 and not enc["weight"]:
        out.append(("DT-03", ""))
    return out


def costs(c: sqlite3.Connection, eid: int) -> dict:
    """Bảng kê: tách phần BHYT chi trả theo tỷ lệ của mã quyền lợi trên thẻ (mô phỏng)."""
    e = c.execute(
        "SELECT e.*,b.rate FROM sim_encounter e LEFT JOIN sim_insurance_card k ON k.id=e.card_id LEFT JOIN sim_benefit_code b ON b.code=k.benefit_code WHERE e.id=?",
        (eid,),
    ).fetchone()
    rate = e["rate"] if e["object_type"] == "bhyt" and e["rate"] else 0
    rows = [
        dict(r)
        for r in c.execute(
            "SELECT o.id,'dv' kind,s.name,s.bhyt_covered,o.qty,o.unit_price,o.bhyt_pay,o.status,o.receipt_id FROM sim_service_order o JOIN sim_service s ON s.id=o.service_id WHERE encounter_id=? ORDER BY o.id",
            (eid,),
        )
    ]
    rows += [
        dict(r)
        for r in c.execute(
            "SELECT p.id,'thuoc' kind,d.name,d.bhyt_covered,p.qty,p.unit_price,p.bhyt_pay,p.status,p.receipt_id FROM sim_prescription_item p JOIN sim_drug d ON d.id=p.drug_id WHERE encounter_id=? AND charge=1 ORDER BY p.id",
            (eid,),
        )
    ]
    for r in rows:
        r["amount"] = r["qty"] * (r["unit_price"] or 0)
        r["bhyt"] = r["amount"] * rate // 100 if r["bhyt_pay"] else 0
        r["patient"] = r["amount"] - r["bhyt"]
    tot = {k: sum(r[k] for r in rows) for k in ("amount", "bhyt", "patient")}
    due = sum(r["patient"] for r in rows if r["status"] == "chua_thu")
    adv = c.execute(
        "SELECT COALESCE(SUM(amount),0) FROM sim_receipt WHERE encounter_id=? AND type='tam_ung' AND cancelled=0",
        (eid,),
    ).fetchone()[0]
    return {"rows": rows, "total": tot, "due": due, "advance": adv, "rate": rate}


def check_claim(c: sqlite3.Connection, eid: int) -> list[dict]:
    """Chạy bộ quy tắc BK-xx cho một lượt khám."""
    e = c.execute(
        "SELECT e.*,k.valid_from,k.valid_to FROM sim_encounter e LEFT JOIN sim_insurance_card k ON k.id=e.card_id WHERE e.id=?",
        (eid,),
    ).fetchone()
    day, found = e["visit_date"], []
    dx = c.execute(
        "SELECT x.*,i.valid_from vf,i.valid_to vt FROM sim_diagnosis x LEFT JOIN sim_icd10 i ON i.code=x.icd_code WHERE encounter_id=?",
        (eid,),
    ).fetchall()
    if not any(r["is_primary"] for r in dx):
        found.append(("BK-01", ""))
    for r in dx:
        if not r["vf"] or r["vf"] > day or (r["vt"] and r["vt"] <= day):
            found.append(("BK-02", r["icd_code"]))
    items = costs(c, eid)["rows"]
    bh = e["object_type"] == "bhyt"
    if (
        bh
        and (not e["valid_to"] or not e["valid_from"] <= day <= e["valid_to"])
        and any(i["bhyt_pay"] for i in items)
    ):
        found.append(("BK-03", "hạn thẻ " + "/".join(reversed((e["valid_to"] or "không có").split("-")))))
    if bh:
        found += [("BK-04", i["name"]) for i in items if i["bhyt_pay"] and not i["bhyt_covered"]]
    for r in c.execute(
        "SELECT o.unit_price,o.service_id,s.name FROM sim_service_order o JOIN sim_service s ON s.id=o.service_id WHERE encounter_id=?",
        (eid,),
    ):
        fp = frame_price(c, "service", r["service_id"], day)
        if fp is not None and fp != r["unit_price"]:
            found.append(("BK-05", f"{r['name']}: {r['unit_price']:,} khác {fp:,}".replace(",", ".")))
    for r in c.execute(
        "SELECT d.name FROM sim_prescription_item p JOIN sim_drug d ON d.id=p.drug_id WHERE encounter_id=? AND rx_type='mua_ngoai' AND charge=1",
        (eid,),
    ):
        found.append(("BK-06", r["name"]))
    if not e["disposition"]:
        found.append(("BK-07", ""))
    out = []
    for code, extra in found:
        if enabled(c, code):
            r = c.execute("SELECT * FROM sim_rule WHERE code=?", (code,)).fetchone()
            out.append(
                {
                    "code": code,
                    "text": r["description"],
                    "extra": extra,
                    "fix": r["fix"],
                    "source": r["source_ref"],
                }
            )
    return out
