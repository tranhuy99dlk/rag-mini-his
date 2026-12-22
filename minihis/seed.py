"""Sinh dữ liệu TỔNG HỢP cho Mini-HIS (seed cố định, sinh lại được). Không lấy dòng nào từ CSDL thật.

Số thẻ dùng mã đối tượng 'XX', CCCD bắt đầu 999, điện thoại bắt đầu 0000: không thể trùng người thật.
Giá tiền, hạn thẻ, mức hưởng đều là GIẢ LẬP. Tên bệnh ICD-10 cần đối chiếu danh mục theo TT 06/2026/TT-BYT.
"""

from __future__ import annotations

import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta

from .db import SCHEMA, connect, db_path
from .rules import RULES

KEEP = ("sim_task_event", "sim_support_ticket", "sim_survey")
HO = "Nguyễn Trần Lê Phạm Hoàng Phan Vũ Đặng Bùi Đỗ".split()
DEM_NAM, DEM_NU = "Văn Hữu Đức Minh Quang".split(), "Thị Ngọc Thu Thanh Kim".split()
TEN_NAM, TEN_NU = (
    "An Bình Cường Dũng Hải Hùng Long Nam Phúc Sơn Tuấn Việt".split(),
    "Anh Bích Chi Dung Hà Hoa Lan Mai Nga Thảo Trang Yến".split(),
)

ICD = """J00|Viêm mũi họng cấp (cảm thường)
J01.9|Viêm xoang cấp, không đặc hiệu
J02.9|Viêm họng cấp, không đặc hiệu
J03.9|Viêm amidan cấp, không đặc hiệu
J06.9|Nhiễm trùng đường hô hấp trên cấp, không đặc hiệu
J18.9|Viêm phổi, không đặc hiệu
J20.9|Viêm phế quản cấp, không đặc hiệu
J30.4|Viêm mũi dị ứng, không đặc hiệu
J45.9|Hen, không đặc hiệu
I10|Tăng huyết áp vô căn (nguyên phát)
I25.9|Bệnh tim thiếu máu cục bộ mạn, không đặc hiệu
E11.9|Đái tháo đường type 2, không có biến chứng
E78.5|Tăng lipid máu, không đặc hiệu
E04.9|Bướu giáp không độc, không đặc hiệu
E05.9|Nhiễm độc giáp, không đặc hiệu
K21.9|Bệnh trào ngược dạ dày – thực quản không có viêm thực quản
K29.7|Viêm dạ dày, không đặc hiệu
K30|Khó tiêu chức năng
K58.9|Hội chứng ruột kích thích không có tiêu chảy
K59.0|Táo bón
A09|Viêm dạ dày – ruột và đại tràng khác có nguồn gốc nhiễm trùng
M54.5|Đau lưng vùng thấp
M54.2|Đau vùng cổ gáy
M17.9|Thoái hóa khớp gối, không đặc hiệu
M10.9|Gút, không đặc hiệu
N39.0|Nhiễm trùng đường tiết niệu, vị trí không xác định
N20.0|Sỏi thận
H10.9|Viêm kết mạc, không đặc hiệu
H66.9|Viêm tai giữa, không đặc hiệu
L20.9|Viêm da cơ địa, không đặc hiệu
L50.9|Mày đay, không đặc hiệu
B35.4|Nấm da thân
R51|Đau đầu
G43.9|Migraine, không đặc hiệu
G47.0|Rối loạn vào giấc và duy trì giấc ngủ (mất ngủ)
F41.1|Rối loạn lo âu lan tỏa
D50.9|Thiếu máu thiếu sắt, không đặc hiệu
S93.4|Bong gân và giãn khớp cổ chân
Z00.0|Khám sức khỏe tổng quát
Z09.9|Khám theo dõi sau điều trị"""

SERVICES = [
    ("KH01", "Khám nội tổng quát", "kham", 1, 50),
    ("KH02", "Khám nhi", "kham", 1, 50),
    ("KH03", "Khám tai mũi họng", "kham", 1, 50),
    ("KH04", "Khám mắt", "kham", 1, 50),
    ("KH05", "Khám theo yêu cầu", "kham", 0, 150),
    ("XN01", "Tổng phân tích tế bào máu ngoại vi", "xn", 1, 45),
    ("XN02", "Định lượng glucose máu", "xn", 1, 22),
    ("XN03", "Định lượng HbA1c", "xn", 1, 100),
    ("XN04", "Định lượng creatinin máu", "xn", 1, 22),
    ("XN05", "Định lượng cholesterol toàn phần", "xn", 1, 27),
    ("XN06", "Tổng phân tích nước tiểu", "xn", 1, 28),
    ("XN07", "Xét nghiệm vi chất theo yêu cầu", "xn", 0, 350),
    ("XN08", "Đo hoạt độ ALT (GPT)", "xn", 1, 22),
    ("CD01", "Siêu âm ổ bụng", "cdha", 1, 45),
    ("CD02", "Siêu âm tuyến giáp", "cdha", 1, 45),
    ("CD03", "Chụp X-quang ngực thẳng", "cdha", 1, 60),
    ("CD04", "Điện tim thường", "cdha", 1, 33),
    ("CD05", "Nội soi tai mũi họng", "cdha", 1, 105),
    ("PT01", "Thay băng vết thương", "pttt", 1, 58),
    ("PT02", "Khí dung mũi họng", "pttt", 1, 20),
    ("PT03", "Lấy dị vật giác mạc nông", "pttt", 1, 83),
    ("TK01", "Sổ khám bệnh", "thu_khac", 0, 10),
    ("TK02", "Sao lục kết quả", "thu_khac", 0, 20),
]
DRUGS = [
    ("Paracetamol 500mg", "viên", 1, 500),
    ("Amoxicillin 500mg", "viên", 1, 1200),
    ("Cefuroxim 500mg", "viên", 1, 6000),
    ("Loratadin 10mg", "viên", 1, 700),
    ("Cetirizin 10mg", "viên", 1, 600),
    ("Omeprazol 20mg", "viên", 1, 900),
    ("Domperidon 10mg", "viên", 1, 600),
    ("Amlodipin 5mg", "viên", 1, 700),
    ("Losartan 50mg", "viên", 1, 1300),
    ("Metformin 500mg", "viên", 1, 800),
    ("Gliclazid 30mg", "viên", 1, 1600),
    ("Atorvastatin 10mg", "viên", 1, 1500),
    ("Ibuprofen 400mg", "viên", 1, 900),
    ("Meloxicam 7,5mg", "viên", 1, 800),
    ("Salbutamol 100mcg/liều", "bình xịt", 1, 60000),
    ("Oresol", "gói", 1, 1500),
    ("Natri clorid 0,9% nhỏ mũi", "lọ", 1, 3000),
    ("Acetylcystein 200mg", "gói", 1, 1100),
    ("Vitamin tổng hợp", "viên", 0, 2500),
    ("Men vi sinh", "gói", 0, 5000),
    ("Canxi – vitamin D", "viên", 0, 3000),
    ("Kem dưỡng ẩm", "tuýp", 0, 90000),
]


def _ins(c, table: str, **kw) -> int:
    return c.execute(
        f"INSERT INTO {table}({','.join(kw)}) VALUES({','.join('?' * len(kw))})", list(kw.values())
    ).lastrowid


def seed(today: date | None = None, n_patients: int = 300, n_history: int = 540) -> None:
    today = today or date.today()
    rnd = random.Random(42)
    d = lambda k: (today + timedelta(days=k)).isoformat()  # noqa: E731
    p = db_path()
    keep: dict[str, list[tuple]] = {}
    if p.exists():  # dữ liệu nghiên cứu (sự kiện, ticket, khảo sát) được giữ lại khi đặt lại ca bệnh
        with closing(connect()) as o:
            for t in KEEP:
                try:
                    keep[t] = [tuple(r) for r in o.execute(f"SELECT * FROM {t}")]
                except sqlite3.OperationalError:
                    pass
    for x in (
        p,
        p.with_name(p.name + "-wal"),
        p.with_name(p.name + "-shm"),
        p.with_name(p.name + "-journal"),
    ):
        x.unlink(missing_ok=True)
    c = connect()
    c.executescript(SCHEMA)
    for t, rows in keep.items():
        if rows:
            c.executemany(f"INSERT INTO {t} VALUES({','.join('?' * len(rows[0]))})", rows)
    for i, (n, dept) in enumerate(
        [
            ("Phòng khám Nội 1", "Khám bệnh"),
            ("Phòng khám Nội 2", "Khám bệnh"),
            ("Phòng khám Nhi", "Khám bệnh"),
            ("Phòng khám Tai mũi họng", "Khám bệnh"),
            ("Phòng khám Mắt", "Khám bệnh"),
            ("Phòng Cận lâm sàng", "Cận lâm sàng"),
        ],
        1,
    ):
        _ins(c, "sim_room", code=f"P{i:02}", name=n, dept=dept)
    for i, r in enumerate(["tiep_don"] * 3 + ["bac_si"] * 5 + ["thu_ngan"] * 2 + ["quan_tri"] * 2, 1):
        ten = {
            "tiep_don": "TIẾP ĐÓN TEST",
            "bac_si": "BS TEST",
            "thu_ngan": "THU NGÂN TEST",
            "quan_tri": "QUẢN TRỊ TEST",
        }[r]
        _ins(c, "sim_user", code=f"NV{i:02}", display_name=f"{ten} {i:02}", role=r)
    for code, rate in (("1", 100), ("2", 100), ("3", 95), ("4", 80), ("5", 100)):
        _ins(
            c,
            "sim_benefit_code",
            code=code,
            rate=rate,
            description="Mức hưởng giả lập theo ký tự quyền lợi trên thẻ",
        )
    for ln in ICD.splitlines():
        code, name = ln.split("|")
        _ins(c, "sim_icd10", code=code, name_vi=name, valid_from="2020-01-01", valid_to=None)
    _ins(
        c,
        "sim_icd10",
        code="TEST-OLD",
        name_vi="Mã giả lập đã ngừng sử dụng",
        valid_from="2020-01-01",
        valid_to=d(-60),
    )
    for code, name, typ, cov, price in SERVICES:
        sid = _ins(c, "sim_service", code=code, name=name, type=typ, bhyt_covered=cov)
        _ins(
            c,
            "sim_price_frame",
            item_type="service",
            item_id=sid,
            price=price * 900,
            valid_from="2020-01-01",
            valid_to=d(-90),
        )
        _ins(
            c,
            "sim_price_frame",
            item_type="service",
            item_id=sid,
            price=price * 1000,
            valid_from=d(-90),
            valid_to=None,
        )
    for i, (name, unit, cov, price) in enumerate(DRUGS, 1):
        gid = _ins(
            c,
            "sim_drug",
            code=f"T{i:03}",
            name=name,
            unit=unit,
            route="Uống" if unit in ("viên", "gói") else "Dùng ngoài",
            bhyt_covered=cov,
        )
        _ins(
            c,
            "sim_price_frame",
            item_type="drug",
            item_id=gid,
            price=price,
            valid_from="2020-01-01",
            valid_to=None,
        )
    sv = {r["code"]: r["id"] for r in c.execute("SELECT code,id FROM sim_service")}
    dr = {r["name"]: r["id"] for r in c.execute("SELECT name,id FROM sim_drug")}
    for name, codes in (
        ("Kiểm tra tăng huyết áp", ["XN02", "XN04", "XN05", "CD04"]),
        ("Theo dõi đái tháo đường", ["XN02", "XN03", "XN04", "XN06"]),
        ("Khám sức khỏe cơ bản", ["XN01", "XN02", "XN06", "CD03"]),
    ):
        _ins(c, "sim_order_template", name=name, service_ids=",".join(str(sv[x]) for x in codes))
    for n, note in (
        ("Sau ăn", "Uống sau ăn"),
        ("Trước ăn", "Uống trước ăn 30 phút"),
        ("Buổi tối", "Uống buổi tối trước khi ngủ"),
        ("Khi sốt", "Uống khi sốt trên 38,5 độ, cách nhau ít nhất 4–6 giờ"),
    ):
        _ins(c, "sim_drug_usage_note", name=n, note=note)
    for r in RULES:
        _ins(c, "sim_rule", **r)

    def patient(i: int, child: bool = False) -> tuple[int, int | None]:
        nam = rnd.random() < 0.5
        name = f"{rnd.choice(HO)} {rnd.choice(DEM_NAM if nam else DEM_NU)} {rnd.choice(TEN_NAM if nam else TEN_NU)}"
        dob = today - timedelta(days=rnd.randint(400, 2000) if child else rnd.randint(18 * 365, 85 * 365))
        pid = _ins(
            c,
            "sim_patient",
            code=f"BN-TEST-{i:04}",
            full_name=name,
            dob=dob.isoformat(),
            sex="Nam" if nam else "Nữ",
            cccd_fake=f"999{i:09}",
            phone_fake=f"0000{i:06}",
            address_fake=f"Tổ {rnd.randint(1, 20)}, phường Giả Lập {rnd.randint(1, 9)}",
            relative_name="NGƯỜI NHÀ TEST" if child else "",
        )
        cid = None
        if i <= 40 or rnd.random() < 0.8:
            bc = "4" if i <= 20 else rnd.choice("23444")
            cid = _ins(
                c,
                "sim_insurance_card",
                patient_id=pid,
                card_no_fake=f"XX{bc}99{i:010}",
                benefit_code=bc,
                valid_from=d(-300),
                valid_to=d(rnd.randint(30, 300)),
            )
        return pid, cid

    pts = [patient(i, child=i in (3, 13, 23) or (i > 40 and i % 9 == 0)) for i in range(1, n_patients + 1)]

    def price(typ: str, iid: int, day: str) -> int:
        return c.execute(
            "SELECT price FROM sim_price_frame WHERE item_type=? AND item_id=? AND valid_from<=? AND (valid_to IS NULL OR valid_to>?) ORDER BY valid_from DESC",
            (typ, iid, day, day),
        ).fetchone()[0]

    def enc(k: int, day: str, room: int = 1, bhyt: bool = True, **kw) -> int:
        pid, cid = pts[k - 1]
        q = c.execute(
            "SELECT COALESCE(MAX(queue_no),0)+1 FROM sim_encounter WHERE visit_date=? AND room_id=?",
            (day, room),
        ).fetchone()[0]
        bhyt = bhyt and cid is not None
        eid = _ins(
            c,
            "sim_encounter",
            patient_id=pid,
            visit_date=day,
            object_type="bhyt" if bhyt else "dich_vu",
            card_id=cid if bhyt else None,
            room_id=room,
            queue_no=q,
            **kw,
        )
        order(eid, "KH01" if room < 3 else f"KH0{room - 1}", day, bhyt)
        return eid

    def order(eid: int, code: str, day: str, bhyt: bool, **kw) -> int:
        cov = c.execute("SELECT bhyt_covered FROM sim_service WHERE code=?", (code,)).fetchone()[0]
        v = {"unit_price": price("service", sv[code], day), "bhyt_pay": int(bhyt and cov)} | kw
        return _ins(c, "sim_service_order", encounter_id=eid, service_id=sv[code], **v)

    def rx(eid: int, name: str, day: str, dose="1 viên", times=2, days=5, typ="tai_quay", **kw) -> None:
        cov = c.execute("SELECT bhyt_covered FROM sim_drug WHERE id=?", (dr[name],)).fetchone()[0]
        v = {
            "charge": int(typ == "tai_quay"),
            "unit_price": price("drug", dr[name], day),
            "bhyt_pay": int(bool(cov) and typ == "tai_quay"),
            "usage_note": "Uống sau ăn",
        } | kw
        _ins(
            c,
            "sim_prescription_item",
            encounter_id=eid,
            rx_type=typ,
            drug_id=dr[name],
            dose=dose,
            times_per_day=times,
            days=days,
            qty=(times or 1) * (days or 1),
            **v,
        )

    def dx(eid: int, code: str, main: int = 1) -> None:
        _ins(c, "sim_diagnosis", encounter_id=eid, icd_code=code, is_primary=main)

    codes = [ln.split("|")[0] for ln in ICD.splitlines()]
    for _ in range(n_history):  # lượt khám cũ, sạch lỗi, đã chốt
        k, day = rnd.randint(41, n_patients), d(-rnd.randint(2, 80))
        e = enc(
            k,
            day,
            rnd.randint(1, 5),
            rnd.random() < 0.85,
            status="da_ket_thuc",
            disposition="ke_toa_ve",
            reason="Khám bệnh",
            locked=1,
        )
        dx(e, rnd.choice(codes))
        if rnd.random() < 0.6:
            order(e, rnd.choice(["XN01", "XN02", "XN06", "CD01", "CD03"]), day, True)
        rx(e, rnd.choice(["Paracetamol 500mg", "Omeprazol 20mg", "Loratadin 10mg"]), day)
        amt = c.execute(
            "SELECT SUM(qty*unit_price) FROM sim_service_order WHERE encounter_id=?", (e,)
        ).fetchone()[0]
        rid = _ins(
            c,
            "sim_receipt",
            encounter_id=e,
            type="thu",
            amount=amt,
            cashier="THU NGÂN TEST 09",
            created_at=day + " 10:00",
        )
        c.execute("UPDATE sim_service_order SET status='da_thu',receipt_id=? WHERE encounter_id=?", (rid, e))
        c.execute(
            "UPDATE sim_prescription_item SET status='da_thu',receipt_id=? WHERE encounter_id=?", (rid, e)
        )

    # ---- Ca hôm nay. Hai bộ tương đương (1–10 và 11–20) cho thử nghiệm có/không có trợ lý
    t = d(0)
    base = {
        "pulse": 78,
        "temperature": 36.8,
        "bp": "120/80",
        "weight": 58,
        "history": "Khởi bệnh 3 ngày",
        "status": "dang_kham",
    }
    done = base | {"disposition": "ke_toa_ve", "status": "da_ket_thuc"}
    for o in (0, 10):
        enc(o + 1, t, reason="Đau đầu, chóng mặt")  # ca khám bình thường
        e = enc(o + 2, t, reason="Ho, đau họng", **done)  # BK-03 thẻ hết hạn
        dx(e, "J02.9")
        rx(e, "Amoxicillin 500mg", t, times=3, days=7)
        c.execute("UPDATE sim_insurance_card SET valid_to=? WHERE patient_id=?", (d(-10), pts[o + 1][0]))
        enc(o + 3, t, room=3, reason="Sốt, ho", **(base | {"weight": None}))  # DT-03 trẻ thiếu cân nặng
        dx(c.execute("SELECT MAX(id) FROM sim_encounter").fetchone()[0], "J20.9")
        e = enc(o + 4, t, reason="Kiểm tra sức khỏe", **done)  # BK-04 DV ngoài danh mục + đã thu tiền
        dx(e, "Z00.0")
        oid = order(e, "XN07", t, True, bhyt_pay=1)
        rid = _ins(
            c,
            "sim_receipt",
            encounter_id=e,
            type="thu",
            amount=80000,
            cashier="THU NGÂN TEST 09",
            created_at=t + " 08:30",
        )
        c.execute("UPDATE sim_service_order SET status='da_thu',receipt_id=? WHERE id=?", (rid, oid))
        e = enc(o + 5, t, reason="Đau lưng", **done)  # BK-01 thiếu chẩn đoán chính
        dx(e, "M54.5", 0)
        rx(e, "Meloxicam 7,5mg", t, times=1, days=10)
        e = enc(o + 6, t, reason="Tái khám", **done)  # BK-02 mã ICD hết hiệu lực
        dx(e, "TEST-OLD")
        e = enc(o + 7, t, reason="Tái khám tăng huyết áp", **base)  # BK-07 chưa xử trí
        dx(e, "I10")
        rx(e, "Amlodipin 5mg", t, times=1, days=30)
        e = enc(o + 8, t, reason="Mệt mỏi", **done)  # BK-06 mua ngoài nhưng tính tiền
        dx(e, "D50.9")
        rx(e, "Vitamin tổng hợp", t, times=1, days=30, typ="mua_ngoai", charge=1)
        e = enc(o + 9, t, reason="Đau bụng", **done)  # BK-05 lệch khung giá
        dx(e, "K29.7")
        order(e, "CD01", t, True, unit_price=40500)
        enc(o + 10, t, reason="Khám theo hẹn", bhyt=False)
    for k in range(21, 31):
        enc(k, t, rnd.randint(1, 5), reason=rnd.choice(["Ho", "Đau bụng", "Tái khám", "Mẩn ngứa"]))
    for k in range(31, 41):
        _ins(
            c,
            "sim_appointment",
            patient_id=pts[k - 1][0],
            appt_date=d(rnd.randint(0, 7)),
            room_id=rnd.randint(1, 5),
            note="Hẹn tái khám",
        )
    c.commit()
    n = {
        x: c.execute(f"SELECT COUNT(*) FROM {x}").fetchone()[0]
        for x in ("sim_patient", "sim_encounter", "sim_service", "sim_drug", "sim_icd10", "sim_rule")
    }
    c.close()
    print("Đã sinh dữ liệu giả lập Mini-HIS:", n)


if __name__ == "__main__":
    seed()
