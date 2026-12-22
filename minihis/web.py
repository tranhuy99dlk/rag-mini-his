"""Mini-HIS: 12 màn hình Mức 1 của một phòng khám ngoại trú giả lập (FastAPI + Jinja2)."""

from __future__ import annotations

from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import rules
from .db import connect

router = APIRouter()
T = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
T.env.filters["vn"] = lambda s: "/".join(reversed(s[:10].split("-"))) if s else ""
T.env.filters["tien"] = lambda n: f"{n or 0:,}".replace(",", ".")
T.env.globals["tro_ly_url"] = ""  # minihis.main điền địa chỉ trợ lý từ config.yaml

ROLE = {"tiep_don": "Tiếp đón", "bac_si": "Bác sĩ", "thu_ngan": "Thu ngân", "quan_tri": "Quản trị"}
STATUS = {"cho_kham": "Chờ khám", "dang_kham": "Đang khám", "da_ket_thuc": "Đã kết thúc"}
DISPO = {
    "hen_tai_kham": "Hẹn tái khám",
    "chuyen_phong": "Chuyển phòng",
    "chuyen_vien": "Chuyển viện",
    "ke_toa_ve": "Kê toa cho về",
}
STYPE = {
    "kham": "Khám",
    "xn": "Xét nghiệm",
    "cdha": "Chẩn đoán hình ảnh",
    "pttt": "Thủ thuật",
    "thu_khac": "Thu khác",
}
OBJ = {"bhyt": "BHYT", "dich_vu": "Dịch vụ"}
MENU = [
    (
        "Tiếp đón",
        [
            ("/his/dang-ky", "Đăng ký khám", "SIM-TD-01"),
            ("/his/tiep-don", "Danh sách tiếp đón", "SIM-TD-02"),
            ("/his/hen-kham", "Hẹn khám", "SIM-TD-03"),
        ],
    ),
    ("Khám bệnh", [("/his/kham", "Danh sách khám", "SIM-KB-01")]),
    (
        "Viện phí",
        [("/his/thu-tien", "Thu tiền", "SIM-VP-01"), ("/his/bang-ke", "Kiểm tra bảng kê", "SIM-VP-02")],
    ),
    (
        "Hệ thống",
        [
            ("/his/danh-muc", "Danh mục và cấu hình", "SIM-DM-01"),
            ("/his/ho-tro", "Gửi yêu cầu hỗ trợ", "SIM-HT-01"),
        ],
    ),
]
SCREENS = {
    "SIM-TD-01": "Tiếp đón > Đăng ký khám",
    "SIM-TD-02": "Tiếp đón > Danh sách tiếp đón",
    "SIM-TD-03": "Tiếp đón > Hẹn khám",
    "SIM-KB-01": "Khám bệnh > Danh sách khám",
    "SIM-KB-02": "Khám bệnh > Khám lâm sàng",
    "SIM-KB-03": "Khám bệnh > Chỉ định dịch vụ",
    "SIM-KB-04": "Khám bệnh > Đơn thuốc",
    "SIM-KB-05": "Khám bệnh > Chuyển viện, nghỉ hưởng BHXH",
    "SIM-VP-01": "Viện phí > Thu tiền",
    "SIM-VP-02": "Viện phí > Kiểm tra bảng kê",
    "SIM-DM-01": "Hệ thống > Danh mục và cấu hình",
    "SIM-HT-01": "Hệ thống > Gửi yêu cầu hỗ trợ",
}


def workday(c) -> str:
    """Ngày làm việc của Mini-HIS = ngày mới nhất trong dữ liệu giả lập, để bộ ca không bị cũ theo thời gian."""
    return c.execute("SELECT MAX(visit_date) FROM sim_encounter").fetchone()[0] or date.today().isoformat()


def nguoi_dung(c, request: Request):
    """Người dùng đang chọn ở góc trên; mặc định là quản trị."""
    uid = request.cookies.get("sim_user", "4")
    return (
        c.execute("SELECT * FROM sim_user WHERE id=?", (uid if uid.isdigit() else 4,)).fetchone()
        or c.execute("SELECT * FROM sim_user WHERE id=4").fetchone()
    )


def page(request: Request, name: str, screen: str, c, **ctx) -> HTMLResponse:
    user = nguoi_dung(c, request)
    return T.TemplateResponse(
        request,
        name,
        ctx
        | {
            "screen": screen,
            "menu": MENU,
            "crumb": SCREENS.get(screen, ""),
            "user": user,
            "users": c.execute("SELECT * FROM sim_user").fetchall(),
            "ROLE": ROLE,
            "STATUS": STATUS,
            "DISPO": DISPO,
            "STYPE": STYPE,
            "OBJ": OBJ,
            "today": workday(c),
            "err": request.query_params.get("err", ""),
            "ok": request.query_params.get("ok", ""),
            "task": request.cookies.get("sim_task", ""),
            "path": request.url.path,
        },
    )


def go(url: str, ok: str = "", err: str = "") -> RedirectResponse:
    q = f"{'&' if '?' in url else '?'}{'err' if err else 'ok'}={quote(err or ok)}" if ok or err else ""
    return RedirectResponse(url + q, 303)


def num(s: str, typ=int):
    try:
        return typ(str(s).replace(",", ".")) if str(s).strip() else None
    except ValueError:
        return None


def log(c, request: Request, action: str, entity: str) -> None:
    c.execute(
        "INSERT INTO sim_audit_log(ts,actor,action,entity) VALUES(?,?,?,?)",
        (datetime.now().isoformat(timespec="seconds"), request.cookies.get("sim_user", "4"), action, entity),
    )


def tev(c, request: Request, event: str, detail: str = "") -> None:
    """Ghi sự kiện khi đang trong một nhiệm vụ thử nghiệm."""
    t = request.cookies.get("sim_task", "")
    if t.count("|") == 2:
        c.execute(
            "INSERT INTO sim_task_event(participant,task_code,condition,event,ts,detail) VALUES(?,?,?,?,?,?)",
            (*t.split("|"), event, datetime.now().isoformat(timespec="milliseconds"), detail),
        )


ENC = """SELECT e.*,p.code pcode,p.full_name,p.dob,p.sex,r.name room,k.card_no_fake,k.valid_from,k.valid_to,b.rate FROM sim_encounter e JOIN sim_patient p ON p.id=e.patient_id
 JOIN sim_room r ON r.id=e.room_id LEFT JOIN sim_insurance_card k ON k.id=e.card_id LEFT JOIN sim_benefit_code b ON b.code=k.benefit_code"""


def get_enc(c, eid: int):
    r = c.execute(ENC + " WHERE e.id=?", (eid,)).fetchone()
    if not r:
        raise HTTPException(404, "không có lượt khám này")
    return r


def locked(c, eid: int) -> str:
    get_enc(c, eid)
    return (
        rules.message(c, "UI-02")
        if c.execute("SELECT locked FROM sim_encounter WHERE id=?", (eid,)).fetchone()[0]
        else ""
    )


@router.post("/his/nguoi-dung")
def set_user(user_id: str = Form(...), back: str = Form("/his/tiep-don")):
    r = RedirectResponse(back if back.startswith("/") and not back.startswith("//") else "/", 303)
    r.set_cookie("sim_user", user_id, samesite="lax")
    return r


# ---------------- Tiếp đón
@router.get("/his/dang-ky")
def dang_ky(request: Request, q: str = "", pid: int | None = None, appt: int | None = None):
    with closing(connect()) as c:
        found = (
            c.execute(
                "SELECT * FROM sim_patient WHERE code LIKE ? OR full_name LIKE ? OR phone_fake LIKE ? ORDER BY id LIMIT 15",
                (f"%{q}%",) * 3,
            ).fetchall()
            if q
            else []
        )
        p = c.execute("SELECT * FROM sim_patient WHERE id=?", (pid,)).fetchone() if pid else None
        card = (
            c.execute(
                "SELECT * FROM sim_insurance_card WHERE patient_id=? ORDER BY id DESC", (pid,)
            ).fetchone()
            if pid
            else None
        )
        ap = c.execute("SELECT * FROM sim_appointment WHERE id=?", (appt,)).fetchone() if appt else None
        return page(
            request,
            "dang_ky.html",
            "SIM-TD-01",
            c,
            q=q,
            found=found,
            p=p,
            card=card,
            appt=ap,
            rooms=c.execute("SELECT * FROM sim_room WHERE dept='Khám bệnh'").fetchall(),
            exams=c.execute("SELECT * FROM sim_service WHERE type='kham' AND locked=0").fetchall(),
        )


@router.post("/his/dang-ky")
def dang_ky_post(
    request: Request,
    pid: str = Form(""),
    full_name: str = Form(""),
    dob: str = Form(""),
    sex: str = Form("Nam"),
    phone: str = Form(""),
    address: str = Form(""),
    relative: str = Form(""),
    object_type: str = Form("bhyt"),
    card_no: str = Form(""),
    valid_from: str = Form(""),
    valid_to: str = Form(""),
    exam: int = Form(...),
    room: int = Form(...),
    reason: str = Form(""),
    appt: str = Form(""),
):
    with closing(connect()) as c:
        back = f"/his/dang-ky{'?pid=' + pid if pid else ''}"
        day = workday(c)
        if not full_name.strip() or not dob:
            return go(back, err="Chưa nhập Họ và tên hoặc Ngày sinh.")
        cn = card_no.strip().upper()
        if object_type == "bhyt" and not (
            len(cn) == 15 and cn[:2].isalpha() and cn[2:].isdigit() and valid_from and valid_to
        ):
            return go(back, err="Đối tượng BHYT cần Số thẻ BHYT đủ 15 ký tự và Giá trị từ, Giá trị đến.")
        if (
            object_type == "bhyt"
            and not c.execute("SELECT 1 FROM sim_benefit_code WHERE code=?", (cn[2],)).fetchone()
        ):
            return go(back, err="Ký tự thứ ba của số thẻ (mã quyền lợi) không hợp lệ.")
        if pid:
            c.execute(
                "UPDATE sim_patient SET full_name=?,dob=?,sex=?,phone_fake=?,address_fake=?,relative_name=? WHERE id=?",
                (full_name, dob, sex, phone, address, relative, int(pid)),
            )
            p = int(pid)
        else:
            n = c.execute("SELECT MAX(id)+1 FROM sim_patient").fetchone()[0]
            p = c.execute(
                "INSERT INTO sim_patient(code,full_name,dob,sex,phone_fake,address_fake,relative_name) VALUES(?,?,?,?,?,?,?)",
                (f"BN-TEST-{n:04}", full_name, dob, sex, phone, address, relative),
            ).lastrowid
        cid = None
        if object_type == "bhyt":
            old = c.execute(
                "SELECT id FROM sim_insurance_card WHERE patient_id=? AND card_no_fake=?", (p, cn)
            ).fetchone()
            if old:
                cid = old[0]
                c.execute(
                    "UPDATE sim_insurance_card SET valid_from=?,valid_to=? WHERE id=?",
                    (valid_from, valid_to, cid),
                )
            else:
                cid = c.execute(
                    "INSERT INTO sim_insurance_card(patient_id,card_no_fake,benefit_code,valid_from,valid_to) VALUES(?,?,?,?,?)",
                    (p, cn, cn[2], valid_from, valid_to),
                ).lastrowid
        q = c.execute(
            "SELECT COALESCE(MAX(queue_no),0)+1 FROM sim_encounter WHERE visit_date=? AND room_id=?",
            (day, room),
        ).fetchone()[0]
        e = c.execute(
            "INSERT INTO sim_encounter(patient_id,visit_date,object_type,card_id,room_id,queue_no,reason) VALUES(?,?,?,?,?,?,?)",
            (p, day, object_type, cid, room, q, reason),
        ).lastrowid
        cov = c.execute("SELECT bhyt_covered FROM sim_service WHERE id=?", (exam,)).fetchone()[0]
        c.execute(
            "INSERT INTO sim_service_order(encounter_id,service_id,unit_price,bhyt_pay) VALUES(?,?,?,?)",
            (e, exam, rules.frame_price(c, "service", exam, day), int(object_type == "bhyt" and cov)),
        )
        if appt:
            c.execute("UPDATE sim_appointment SET status='da_den' WHERE id=?", (int(appt),))
        log(c, request, "dang_ky", str(e))
        c.commit()
        warn = (
            " Cảnh báo: thẻ BHYT không còn giá trị tại ngày khám."
            if cid and not valid_from <= day <= valid_to
            else ""
        )
        return go(f"/his/phieu-dang-ky/{e}", ok=f"Đã đăng ký khám, số thứ tự {q}.{warn}")


@router.get("/his/phieu-dang-ky/{eid}")
def phieu_dk(request: Request, eid: int):
    with closing(connect()) as c:
        return page(request, "phieu.html", "SIM-TD-01", c, e=get_enc(c, eid), kind="dk")


@router.get("/his/tiep-don")
def tiep_don(request: Request, ngay: str = "", q: str = "", sua: int | None = None):
    with closing(connect()) as c:
        ngay = ngay or workday(c)
        rows = c.execute(
            ENC + " WHERE e.visit_date=? AND (p.full_name LIKE ? OR p.code LIKE ?) ORDER BY e.id",
            (ngay, f"%{q}%", f"%{q}%"),
        ).fetchall()
        return page(
            request,
            "tiep_don.html",
            "SIM-TD-02",
            c,
            rows=rows,
            ngay=ngay,
            q=q,
            e=get_enc(c, sua) if sua else None,
        )


@router.post("/his/tiep-don/{eid}")
def tiep_don_sua(
    request: Request,
    eid: int,
    object_type: str = Form(...),
    valid_from: str = Form(""),
    valid_to: str = Form(""),
    reason: str = Form(""),
):
    with closing(connect()) as c:
        if m := locked(c, eid):
            tev(c, request, "error", "UI-02")
            c.commit()
            return go(f"/his/tiep-don?sua={eid}", err=m)
        e = get_enc(c, eid)
        cid = (
            e["card_id"]
            or (
                c.execute(
                    "SELECT id FROM sim_insurance_card WHERE patient_id=? ORDER BY id DESC",
                    (e["patient_id"],),
                ).fetchone()
                or [None]
            )[0]
        )
        if object_type == "bhyt" and not cid:
            return go(
                f"/his/tiep-don?sua={eid}",
                err="Người bệnh chưa có thẻ BHYT. Đăng ký thẻ ở màn hình Đăng ký khám.",
            )
        c.execute(
            "UPDATE sim_encounter SET object_type=?,card_id=?,reason=? WHERE id=?",
            (object_type, cid if object_type == "bhyt" else None, reason, eid),
        )
        if object_type == "bhyt" and valid_from and valid_to:
            c.execute(
                "UPDATE sim_insurance_card SET valid_from=?,valid_to=? WHERE id=?",
                (valid_from, valid_to, cid),
            )
        if object_type == "dich_vu":
            c.execute(
                "UPDATE sim_service_order SET bhyt_pay=0 WHERE encounter_id=? AND status='chua_thu'", (eid,)
            )
            c.execute(
                "UPDATE sim_prescription_item SET bhyt_pay=0 WHERE encounter_id=? AND status='chua_thu'",
                (eid,),
            )
        log(c, request, "sua_tiep_don", str(eid))
        c.commit()
        return go("/his/tiep-don", ok="Đã lưu thông tin tiếp đón.")


@router.get("/his/hen-kham")
def hen_kham(request: Request, q: str = ""):
    with closing(connect()) as c:
        rows = c.execute(
            "SELECT a.*,p.code pcode,p.full_name,r.name room FROM sim_appointment a JOIN sim_patient p ON p.id=a.patient_id JOIN sim_room r ON r.id=a.room_id ORDER BY appt_date,a.id"
        ).fetchall()
        found = (
            c.execute(
                "SELECT * FROM sim_patient WHERE code LIKE ? OR full_name LIKE ? LIMIT 15", (f"%{q}%",) * 2
            ).fetchall()
            if q
            else []
        )
        return page(
            request,
            "hen_kham.html",
            "SIM-TD-03",
            c,
            rows=rows,
            found=found,
            q=q,
            rooms=c.execute("SELECT * FROM sim_room WHERE dept='Khám bệnh'").fetchall(),
        )


@router.post("/his/hen-kham")
def hen_kham_post(
    patient_id: int = Form(...), appt_date: str = Form(...), room_id: int = Form(...), note: str = Form("")
):
    with closing(connect()) as c:
        if appt_date < workday(c):
            return go("/his/hen-kham", err="Ngày hẹn không được trước ngày làm việc.")
        c.execute(
            "INSERT INTO sim_appointment(patient_id,appt_date,room_id,note) VALUES(?,?,?,?)",
            (patient_id, appt_date, room_id, note),
        )
        c.commit()
        return go("/his/hen-kham", ok="Đã đặt hẹn.")


@router.post("/his/hen-kham/{aid}/huy")
def hen_huy(aid: int):
    with closing(connect()) as c:
        c.execute("UPDATE sim_appointment SET status='da_huy' WHERE id=?", (aid,))
        c.commit()
        return go("/his/hen-kham", ok="Đã hủy hẹn.")


# ---------------- Khám bệnh
@router.get("/his/kham")
def ds_kham(request: Request, ngay: str = "", phong: str = "", tt: str = ""):
    with closing(connect()) as c:
        ngay = ngay or workday(c)
        w, a = " WHERE e.visit_date=?", [ngay]
        if phong:
            w, a = w + " AND e.room_id=?", [*a, phong]
        if tt:
            w, a = w + " AND e.status=?", [*a, tt]
        return page(
            request,
            "ds_kham.html",
            "SIM-KB-01",
            c,
            rows=c.execute(ENC + w + " ORDER BY e.room_id,e.queue_no", a).fetchall(),
            ngay=ngay,
            phong=phong,
            tt=tt,
            rooms=c.execute("SELECT * FROM sim_room WHERE dept='Khám bệnh'").fetchall(),
        )


@router.post("/his/kham/{eid}/goi")
def goi_kham(eid: int):
    with closing(connect()) as c:
        c.execute("UPDATE sim_encounter SET status='dang_kham' WHERE id=? AND status='cho_kham'", (eid,))
        c.commit()
        return go(f"/his/kham/{eid}")


@router.get("/his/kham/{eid}")
def kham_ls(request: Request, eid: int):
    with closing(connect()) as c:
        e = get_enc(c, eid)
        dx = c.execute(
            "SELECT x.*,i.name_vi FROM sim_diagnosis x LEFT JOIN sim_icd10 i ON i.code=x.icd_code WHERE encounter_id=? ORDER BY is_primary DESC,x.id",
            (eid,),
        ).fetchall()
        his = c.execute(
            "SELECT e.id,e.visit_date,r.name room,(SELECT group_concat(icd_code,', ') FROM sim_diagnosis WHERE encounter_id=e.id) dx FROM sim_encounter e JOIN sim_room r ON r.id=e.room_id WHERE patient_id=? AND e.id<>? ORDER BY visit_date DESC LIMIT 8",
            (e["patient_id"], eid),
        ).fetchall()
        return page(
            request,
            "kham.html",
            "SIM-KB-02",
            c,
            e=e,
            dx=dx,
            his=his,
            tab="kham",
            icd=c.execute("SELECT * FROM sim_icd10 ORDER BY code").fetchall(),
        )


@router.post("/his/kham/{eid}/luu")
def kham_luu(
    request: Request,
    eid: int,
    pulse: str = Form(""),
    temperature: str = Form(""),
    bp: str = Form(""),
    weight: str = Form(""),
    history: str = Form(""),
    diagnosis_text: str = Form(""),
    disposition: str = Form(""),
    action: str = Form("luu"),
):
    with closing(connect()) as c:
        if m := locked(c, eid):
            tev(c, request, "error", "UI-02")
            c.commit()
            return go(f"/his/kham/{eid}", err=m)
        c.execute(
            "UPDATE sim_encounter SET pulse=?,temperature=?,bp=?,weight=?,history=?,diagnosis_text=?,disposition=? WHERE id=?",
            (
                num(pulse),
                num(temperature, float),
                bp,
                num(weight, float),
                history,
                diagnosis_text,
                disposition or None,
                eid,
            ),
        )
        if action == "ket_thuc":
            miss = [] if disposition or not rules.enabled(c, "BK-07") else ["BK-07"]
            if (
                rules.enabled(c, "BK-01")
                and not c.execute(
                    "SELECT 1 FROM sim_diagnosis WHERE encounter_id=? AND is_primary=1", (eid,)
                ).fetchone()
            ):
                miss.append("BK-01")
            if miss:
                tev(c, request, "error", ",".join(miss))
                c.commit()
                return go(
                    f"/his/kham/{eid}",
                    err="Chưa kết thúc khám được. " + " ".join(rules.message(c, m) for m in miss),
                )
            c.execute("UPDATE sim_encounter SET status='da_ket_thuc' WHERE id=?", (eid,))
        log(c, request, "kham_" + action, str(eid))
        c.commit()
        return go(
            f"/his/kham/{eid}", ok="Đã kết thúc khám." if action == "ket_thuc" else "Đã lưu thông tin khám."
        )


@router.post("/his/kham/{eid}/chan-doan")
def them_dx(request: Request, eid: int, icd: str = Form(...), is_primary: str = Form("")):
    with closing(connect()) as c:
        if m := locked(c, eid):
            return go(f"/his/kham/{eid}", err=m)
        code = icd.split(" ")[0].strip().upper()
        r = c.execute("SELECT * FROM sim_icd10 WHERE code=?", (code,)).fetchone()
        if not r:
            return go(f"/his/kham/{eid}", err=f"Không có mã ICD-10 {code} trong danh mục.")
        if rules.enabled(c, "BK-02") and r["valid_to"] and r["valid_to"] <= workday(c):
            tev(c, request, "error", "BK-02")
            c.commit()
            return go(f"/his/kham/{eid}", err=rules.message(c, "BK-02", code))
        if is_primary:
            c.execute("UPDATE sim_diagnosis SET is_primary=0 WHERE encounter_id=?", (eid,))
        c.execute("DELETE FROM sim_diagnosis WHERE encounter_id=? AND icd_code=?", (eid, code))
        c.execute(
            "INSERT INTO sim_diagnosis(encounter_id,icd_code,is_primary) VALUES(?,?,?)",
            (eid, code, int(bool(is_primary))),
        )
        c.commit()
        return go(f"/his/kham/{eid}", ok=f"Đã thêm chẩn đoán {code}.")


@router.post("/his/kham/{eid}/chan-doan/{did}/xoa")
def xoa_dx(eid: int, did: int):
    with closing(connect()) as c:
        if m := locked(c, eid):
            return go(f"/his/kham/{eid}", err=m)
        c.execute("DELETE FROM sim_diagnosis WHERE id=? AND encounter_id=?", (did, eid))
        c.commit()
        return go(f"/his/kham/{eid}", ok="Đã xóa chẩn đoán.")


@router.get("/his/kham/{eid}/chi-dinh")
def chi_dinh(request: Request, eid: int):
    with closing(connect()) as c:
        return page(
            request,
            "chi_dinh.html",
            "SIM-KB-03",
            c,
            e=get_enc(c, eid),
            tab="chi_dinh",
            services=c.execute("SELECT * FROM sim_service WHERE locked=0 ORDER BY type,code").fetchall(),
            rows=c.execute(
                "SELECT o.*,s.name,s.type,s.bhyt_covered FROM sim_service_order o JOIN sim_service s ON s.id=o.service_id WHERE encounter_id=? ORDER BY o.id",
                (eid,),
            ).fetchall(),
            tpls=c.execute("SELECT * FROM sim_order_template").fetchall(),
        )


@router.post("/his/kham/{eid}/chi-dinh")
def chi_dinh_them(
    request: Request, eid: int, service_id: str = Form(""), template_id: str = Form(""), qty: int = Form(1)
):
    with closing(connect()) as c:
        u = f"/his/kham/{eid}/chi-dinh"
        if m := locked(c, eid):
            return go(u, err=m)
        e = get_enc(c, eid)
        ids = (
            c.execute("SELECT service_ids FROM sim_order_template WHERE id=?", (template_id,))
            .fetchone()[0]
            .split(",")
            if template_id
            else [service_id]
            if service_id
            else []
        )
        if not ids:
            return go(u, err="Chưa chọn dịch vụ hoặc mẫu chỉ định.")
        for i in ids:
            cov = c.execute("SELECT bhyt_covered FROM sim_service WHERE id=?", (i,)).fetchone()[0]
            c.execute(
                "INSERT INTO sim_service_order(encounter_id,service_id,qty,unit_price,bhyt_pay) VALUES(?,?,?,?,?)",
                (
                    eid,
                    i,
                    max(1, qty),
                    rules.frame_price(c, "service", int(i), e["visit_date"]),
                    int(e["object_type"] == "bhyt" and cov),
                ),
            )
        c.commit()
        return go(u, ok=f"Đã thêm {len(ids)} dịch vụ.")


@router.post("/his/kham/{eid}/chi-dinh/{oid}")
def chi_dinh_sua(
    request: Request,
    eid: int,
    oid: int,
    action: str = Form(...),
    bhyt_pay: str = Form(""),
    qty: int = Form(1),
):
    with closing(connect()) as c:
        u = f"/his/kham/{eid}/chi-dinh"
        if m := locked(c, eid):
            return go(u, err=m)
        o = c.execute(
            "SELECT o.*,e.visit_date FROM sim_service_order o JOIN sim_encounter e ON e.id=o.encounter_id WHERE o.id=? AND encounter_id=?",
            (oid, eid),
        ).fetchone()
        if o["status"] == "da_thu" and rules.enabled(c, "UI-01"):
            tev(c, request, "error", "UI-01")
            c.commit()
            return go(u, err=rules.message(c, "UI-01"))
        if action == "xoa":
            c.execute("DELETE FROM sim_service_order WHERE id=?", (oid,))
        elif action == "gia":
            c.execute(
                "UPDATE sim_service_order SET unit_price=? WHERE id=?",
                (rules.frame_price(c, "service", o["service_id"], o["visit_date"]), oid),
            )
        else:
            c.execute(
                "UPDATE sim_service_order SET bhyt_pay=?,qty=? WHERE id=?",
                (int(bool(bhyt_pay)), max(1, qty), oid),
            )
        c.commit()
        return go(
            u,
            ok={"xoa": "Đã xóa chỉ định.", "gia": "Đã cập nhật giá theo khung giá hiện hành."}.get(
                action, "Đã lưu chỉ định."
            ),
        )


@router.get("/his/kham/{eid}/don-thuoc")
def don_thuoc(request: Request, eid: int):
    with closing(connect()) as c:
        e = get_enc(c, eid)
        old = c.execute(
            "SELECT e.id,e.visit_date FROM sim_encounter e WHERE patient_id=? AND e.id<>? AND EXISTS(SELECT 1 FROM sim_prescription_item WHERE encounter_id=e.id) ORDER BY visit_date DESC LIMIT 5",
            (e["patient_id"], eid),
        ).fetchall()
        return page(
            request,
            "don_thuoc.html",
            "SIM-KB-04",
            c,
            e=e,
            tab="don_thuoc",
            drugs=c.execute("SELECT * FROM sim_drug WHERE locked=0 ORDER BY name").fetchall(),
            old=old,
            rows=c.execute(
                "SELECT p.*,d.name,d.unit,d.bhyt_covered FROM sim_prescription_item p JOIN sim_drug d ON d.id=p.drug_id WHERE encounter_id=? ORDER BY p.id",
                (eid,),
            ).fetchall(),
            notes=c.execute("SELECT * FROM sim_drug_usage_note").fetchall(),
        )


@router.post("/his/kham/{eid}/don-thuoc")
def don_thuoc_them(
    request: Request,
    eid: int,
    drug_id: int = Form(...),
    rx_type: str = Form("tai_quay"),
    dose: str = Form(""),
    times: str = Form(""),
    days: str = Form(""),
    note: str = Form(""),
    long_term: str = Form(""),
):
    with closing(connect()) as c:
        u = f"/his/kham/{eid}/don-thuoc"
        if m := locked(c, eid):
            return go(u, err=m)
        e = get_enc(c, eid)
        t, d = num(times), num(days)
        if bad := rules.check_rx(c, e, e["dob"], dose, t, d, bool(long_term)):
            tev(c, request, "error", ",".join(b[0] for b in bad))
            c.commit()
            return go(u, err=" ".join(rules.message(c, *b) for b in bad))
        g = c.execute("SELECT * FROM sim_drug WHERE id=?", (drug_id,)).fetchone()
        q = (
            1
            if g["unit"] in ("lọ", "tuýp", "bình xịt")
            else max(1, round((num(dose.split(" ")[0], float) or 1) * (t or 1) * (d or 1)))
        )
        inside = rx_type == "tai_quay"
        c.execute(
            "INSERT INTO sim_prescription_item(encounter_id,rx_type,drug_id,dose,times_per_day,days,qty,usage_note,long_term,charge,unit_price,bhyt_pay) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                eid,
                rx_type,
                drug_id,
                dose,
                t,
                d,
                q,
                note,
                int(bool(long_term)),
                int(inside),
                rules.frame_price(c, "drug", drug_id, e["visit_date"]),
                int(inside and e["object_type"] == "bhyt" and g["bhyt_covered"]),
            ),
        )
        c.commit()
        return go(u, ok=f"Đã thêm {g['name']}.")


@router.post("/his/kham/{eid}/don-thuoc/dung-lai")
def dung_lai(eid: int, old_id: int = Form(...)):
    with closing(connect()) as c:
        u = f"/his/kham/{eid}/don-thuoc"
        if m := locked(c, eid):
            return go(u, err=m)
        e, n, skip = get_enc(c, eid), 0, 0
        for r in c.execute(
            "SELECT p.*,d.bhyt_covered,d.locked FROM sim_prescription_item p JOIN sim_drug d ON d.id=p.drug_id JOIN sim_encounter x ON x.id=p.encounter_id WHERE encounter_id=? AND x.patient_id=?",
            (old_id, e["patient_id"]),
        ).fetchall():
            if r["locked"] or rules.check_rx(
                c, e, e["dob"], r["dose"], r["times_per_day"], r["days"], bool(r["long_term"])
            ):
                skip += 1
                continue
            c.execute(
                "INSERT INTO sim_prescription_item(encounter_id,rx_type,drug_id,dose,times_per_day,days,qty,usage_note,long_term,charge,unit_price,bhyt_pay) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    eid,
                    r["rx_type"],
                    r["drug_id"],
                    r["dose"],
                    r["times_per_day"],
                    r["days"],
                    r["qty"],
                    r["usage_note"],
                    r["long_term"],
                    r["charge"],
                    rules.frame_price(c, "drug", r["drug_id"], e["visit_date"]),
                    int(r["charge"] and e["object_type"] == "bhyt" and r["bhyt_covered"]),
                ),
            )
            n += 1
        c.commit()
        return go(
            u,
            ok=f"Đã dùng lại {n} thuốc từ đơn cũ."
            + (f" Bỏ qua {skip} thuốc không đạt quy tắc kê đơn." if skip else ""),
        )


@router.post("/his/kham/{eid}/don-thuoc/{iid}")
def don_thuoc_sua(
    request: Request,
    eid: int,
    iid: int,
    action: str = Form(...),
    charge: str = Form(""),
    bhyt_pay: str = Form(""),
):
    with closing(connect()) as c:
        u = f"/his/kham/{eid}/don-thuoc"
        if m := locked(c, eid):
            return go(u, err=m)
        r = c.execute(
            "SELECT * FROM sim_prescription_item WHERE id=? AND encounter_id=?", (iid, eid)
        ).fetchone()
        if r["status"] == "da_thu" and rules.enabled(c, "UI-01"):
            tev(c, request, "error", "UI-01")
            c.commit()
            return go(u, err=rules.message(c, "UI-01"))
        if action == "xoa":
            c.execute("DELETE FROM sim_prescription_item WHERE id=?", (iid,))
        else:
            c.execute(
                "UPDATE sim_prescription_item SET charge=?,bhyt_pay=? WHERE id=?",
                (int(bool(charge)), int(bool(bhyt_pay)), iid),
            )
        c.commit()
        return go(u, ok="Đã xóa thuốc." if action == "xoa" else "Đã lưu dòng thuốc.")


@router.get("/his/kham/{eid}/giay-to")
def giay_to(request: Request, eid: int):
    with closing(connect()) as c:
        return page(
            request,
            "giay_to.html",
            "SIM-KB-05",
            c,
            e=get_enc(c, eid),
            tab="giay_to",
            ref=c.execute("SELECT * FROM sim_referral WHERE encounter_id=?", (eid,)).fetchone(),
            sick=c.execute("SELECT * FROM sim_sick_leave WHERE encounter_id=?", (eid,)).fetchone(),
        )


@router.post("/his/kham/{eid}/giay-to")
def giay_to_post(
    request: Request,
    eid: int,
    kind: str = Form(...),
    to_facility: str = Form(""),
    reason: str = Form(""),
    days: str = Form(""),
    from_date: str = Form(""),
    workplace: str = Form(""),
):
    with closing(connect()) as c:
        u = f"/his/kham/{eid}/giay-to"
        if m := locked(c, eid):
            return go(u, err=m)
        if kind == "chuyen_vien":
            if not to_facility.strip() or not reason.strip():
                return go(u, err="Cần nhập Nơi chuyển đến và Lý do chuyển.")
            c.execute("INSERT OR REPLACE INTO sim_referral VALUES(?,?,?)", (eid, to_facility, reason))
        else:
            n = num(days)
            if not n or n < 1 or not from_date:
                return go(u, err="Cần nhập Số ngày nghỉ và Từ ngày.")
            if n > 30 and rules.enabled(c, "NB-01"):
                tev(c, request, "error", "NB-01")
                c.commit()
                return go(u, err=rules.message(c, "NB-01", f"{n} ngày"))
            c.execute("INSERT OR REPLACE INTO sim_sick_leave VALUES(?,?,?,?)", (eid, n, from_date, workplace))
        c.commit()
        return go(u, ok="Đã lưu giấy.")


@router.get("/his/kham/{eid}/giay-to/xem")
def giay_to_xem(request: Request, eid: int, kind: str = "nghi_bhxh"):
    with closing(connect()) as c:
        e = get_enc(c, eid)
        sick = c.execute("SELECT * FROM sim_sick_leave WHERE encounter_id=?", (eid,)).fetchone()
        end = (
            (date.fromisoformat(sick["from_date"]) + timedelta(days=sick["days"] - 1)).isoformat()
            if sick
            else ""
        )
        dx = c.execute(
            "SELECT x.icd_code,i.name_vi FROM sim_diagnosis x JOIN sim_icd10 i ON i.code=x.icd_code WHERE encounter_id=? ORDER BY is_primary DESC",
            (eid,),
        ).fetchall()
        return page(
            request,
            "phieu.html",
            "SIM-KB-05",
            c,
            e=e,
            kind=kind,
            sick=sick,
            end=end,
            dx=dx,
            ref=c.execute("SELECT * FROM sim_referral WHERE encounter_id=?", (eid,)).fetchone(),
        )


# ---------------- Viện phí
@router.get("/his/thu-tien")
def thu_tien(request: Request, eid: int | None = None, q: str = ""):
    with closing(connect()) as c:
        day = workday(c)
        rows = [
            dict(r) | {"due": rules.costs(c, r["id"])["due"]}
            for r in c.execute(
                ENC + " WHERE e.visit_date=? AND (p.full_name LIKE ? OR p.code LIKE ?) ORDER BY e.id",
                (day, f"%{q}%", f"%{q}%"),
            ).fetchall()
        ]
        return page(
            request,
            "thu_tien.html",
            "SIM-VP-01",
            c,
            rows=rows,
            q=q,
            e=get_enc(c, eid) if eid else None,
            cost=rules.costs(c, eid) if eid else None,
            receipts=c.execute(
                "SELECT * FROM sim_receipt WHERE encounter_id=? ORDER BY id", (eid,)
            ).fetchall()
            if eid
            else [],
        )


@router.post("/his/thu-tien/{eid}")
def thu_tien_post(request: Request, eid: int, action: str = Form(...), amount: str = Form("")):
    with closing(connect()) as c:
        u = f"/his/thu-tien?eid={eid}"
        if m := locked(c, eid):
            return go(u, err=m)
        who, now = request.cookies.get("sim_user", "9"), datetime.now().strftime("%Y-%m-%d %H:%M")
        cashier = (
            c.execute(
                "SELECT display_name FROM sim_user WHERE id=?", (who if who.isdigit() else 9,)
            ).fetchone()
            or ["THU NGÂN TEST"]
        )[0]
        if action == "tam_ung":
            a = num(amount.replace(".", ""))
            if not a or a <= 0:
                return go(u, err="Số tiền tạm ứng không hợp lệ.")
            c.execute(
                "INSERT INTO sim_receipt(encounter_id,type,amount,cashier,created_at) VALUES(?,?,?,?,?)",
                (eid, "tam_ung", a, cashier, now),
            )
        else:
            cost = rules.costs(c, eid)
            if not any(r["status"] == "chua_thu" for r in cost["rows"]):
                return go(u, err="Không còn khoản nào chưa thu.")
            rid = c.execute(
                "INSERT INTO sim_receipt(encounter_id,type,amount,cashier,created_at) VALUES(?,?,?,?,?)",
                (eid, "thu", cost["due"], cashier, now),
            ).lastrowid
            for t in ("sim_service_order", "sim_prescription_item"):
                c.execute(
                    f"UPDATE {t} SET status='da_thu',receipt_id=? WHERE encounter_id=? AND status='chua_thu'",
                    (rid, eid),
                )
        log(c, request, action, str(eid))
        c.commit()
        return go(u, ok="Đã lưu phiếu tạm ứng." if action == "tam_ung" else "Đã thu tiền.")


@router.post("/his/phieu-thu/{rid}/huy")
def huy_phieu(request: Request, rid: int):
    with closing(connect()) as c:
        r = c.execute("SELECT * FROM sim_receipt WHERE id=?", (rid,)).fetchone()
        u = f"/his/thu-tien?eid={r['encounter_id']}"
        if m := locked(c, r["encounter_id"]):
            return go(u, err=m)
        c.execute("UPDATE sim_receipt SET cancelled=1 WHERE id=?", (rid,))
        for t in ("sim_service_order", "sim_prescription_item"):
            c.execute(f"UPDATE {t} SET status='chua_thu',receipt_id=NULL WHERE receipt_id=?", (rid,))
        log(c, request, "huy_phieu_thu", str(rid))
        c.commit()
        return go(u, ok="Đã hủy phiếu thu. Các dòng trong phiếu trở về trạng thái chưa thu.")


@router.get("/his/bang-ke")
def bang_ke(request: Request, eid: int | None = None, kt: int = 0):
    with closing(connect()) as c:
        rows = c.execute(ENC + " WHERE e.visit_date=? ORDER BY e.id", (workday(c),)).fetchall()
        errs = rules.check_claim(c, eid) if eid and kt else None
        if errs:
            tev(c, request, "error", ",".join(x["code"] for x in errs))
            c.commit()
        return page(
            request,
            "bang_ke.html",
            "SIM-VP-02",
            c,
            rows=rows,
            e=get_enc(c, eid) if eid else None,
            cost=rules.costs(c, eid) if eid else None,
            errs=errs,
        )


@router.post("/his/bang-ke/{eid}")
def bang_ke_post(request: Request, eid: int, action: str = Form(...)):
    with closing(connect()) as c:
        u = f"/his/bang-ke?eid={eid}&kt=1"
        if action == "mo":
            c.execute("UPDATE sim_encounter SET locked=0 WHERE id=?", (eid,))
            c.commit()
            return go(f"/his/bang-ke?eid={eid}", ok="Đã mở chốt bảng kê.")
        if rules.check_claim(c, eid):
            return go(u, err="Bảng kê còn lỗi, chưa chốt được.")
        if any(r["status"] == "chua_thu" for r in rules.costs(c, eid)["rows"]):
            return go(u, err="Còn khoản chưa thu tiền, chưa chốt được. Vào Thu tiền để thu trước.")
        c.execute("UPDATE sim_encounter SET locked=1 WHERE id=?", (eid,))
        log(c, request, "chot_bang_ke", str(eid))
        c.commit()
        return go(u, ok="Đã chốt bảng kê.")


# ---------------- Hệ thống
@router.get("/his/danh-muc")
def danh_muc(request: Request, tab: str = "dich_vu", q: str = ""):
    sql = {
        "dich_vu": "SELECT s.*,(SELECT price FROM sim_price_frame WHERE item_type='service' AND item_id=s.id AND valid_to IS NULL) price FROM sim_service s WHERE name LIKE ? ORDER BY code",
        "thuoc": "SELECT s.*,(SELECT price FROM sim_price_frame WHERE item_type='drug' AND item_id=s.id AND valid_to IS NULL) price FROM sim_drug s WHERE name LIKE ? ORDER BY name",
        "icd": "SELECT * FROM sim_icd10 WHERE name_vi LIKE ? OR code LIKE ?",
        "nhan_vien": "SELECT * FROM sim_user WHERE display_name LIKE ?",
        "cau_hinh": "SELECT * FROM sim_rule WHERE description LIKE ? OR code LIKE ?",
    }
    with closing(connect()) as c:
        tab = tab if tab in sql else "dich_vu"
        return page(
            request,
            "danh_muc.html",
            "SIM-DM-01",
            c,
            tab=tab,
            q=q,
            rows=c.execute(sql[tab], (f"%{q}%",) * sql[tab].count("?")).fetchall(),
        )


@router.post("/his/danh-muc")
def danh_muc_post(request: Request, tab: str = Form(...), id: str = Form(...), value: str = Form("")):
    with closing(connect()) as c:
        if tab == "cau_hinh":
            c.execute("UPDATE sim_rule SET enabled=1-enabled WHERE code=?", (id,))
        elif tab in ("dich_vu", "thuoc"):
            tb, typ = ("sim_service", "service") if tab == "dich_vu" else ("sim_drug", "drug")
            if value:
                p = num(value.replace(".", ""))
                if p is None or p < 0:
                    return go(f"/his/danh-muc?tab={tab}", err="Giá không hợp lệ.")
                day = workday(c)
                c.execute(
                    "DELETE FROM sim_price_frame WHERE item_type=? AND item_id=? AND valid_from=?",
                    (typ, id, day),
                )
                c.execute(
                    "UPDATE sim_price_frame SET valid_to=? WHERE item_type=? AND item_id=? AND valid_to IS NULL",
                    (day, typ, id),
                )
                c.execute(
                    "INSERT INTO sim_price_frame(item_type,item_id,price,valid_from) VALUES(?,?,?,?)",
                    (typ, id, p, day),
                )
            else:
                c.execute(f"UPDATE {tb} SET locked=1-locked WHERE id=?", (id,))
        log(c, request, "danh_muc_" + tab, id)
        c.commit()
        return go(f"/his/danh-muc?tab={tab}", ok="Đã cập nhật.")


@router.get("/his/ho-tro")
def ho_tro(request: Request, tu: str = ""):
    with closing(connect()) as c:
        return page(
            request,
            "ho_tro.html",
            "SIM-HT-01",
            c,
            tu=tu,
            SCREENS=SCREENS,
            rows=c.execute("SELECT * FROM sim_support_ticket ORDER BY id DESC LIMIT 20").fetchall(),
        )


@router.post("/his/ho-tro")
def ho_tro_post(
    request: Request,
    screen_code: str = Form(""),
    category: str = Form(""),
    content: str = Form(...),
    asked: str = Form(""),
):
    from src.common.pii import scrub

    with closing(connect()) as c:
        part = request.cookies.get("sim_task", "").split("|")[0]
        c.execute(
            "INSERT INTO sim_support_ticket(created_at,screen_code,category,content,asked_assistant,participant) VALUES(?,?,?,?,?,?)",
            (
                datetime.now().isoformat(timespec="seconds"),
                screen_code,
                category,
                scrub(content)[0],
                int(bool(asked)),
                part,
            ),
        )
        tev(c, request, "ticket", screen_code)
        c.commit()
        return go("/his/ho-tro", ok="Đã gửi yêu cầu hỗ trợ.")
