"""Mini-HIS chạy trọn luồng và API trợ lý."""

import re
import sqlite3
from contextlib import closing
from urllib.parse import unquote

import pytest

from minihis.db import connect, db_path
from src.eval import online
from src.eval.stats import kappa, mcnemar


def eid_of(n):
    with closing(connect()) as c:
        return c.execute(
            "SELECT e.id FROM sim_encounter e JOIN sim_patient p ON p.id=e.patient_id WHERE p.code=? AND e.visit_date=(SELECT MAX(visit_date) FROM sim_encounter)",
            (f"BN-TEST-{n:04}",),
        ).fetchone()[0]


def post(c, u, **d):
    r = c.post(u, data=d, follow_redirects=False)
    assert r.status_code == 303, (u, r.status_code, r.text[:300])
    return unquote(r.headers["location"])


def codes(c, eid):
    return set(re.findall(r"\b(?:BK)-\d\d\b", c.get(f"/his/bang-ke?eid={eid}&kt=1").text))


def test_all_pages(client):
    e = eid_of(2)
    for u in [
        "/his/dang-ky",
        "/his/dang-ky?q=BN-TEST-0002",
        f"/his/phieu-dang-ky/{e}",
        "/his/tiep-don",
        f"/his/tiep-don?sua={e}",
        "/his/hen-kham",
        "/his/kham",
        f"/his/kham/{e}",
        f"/his/kham/{e}/chi-dinh",
        f"/his/kham/{e}/don-thuoc",
        f"/his/kham/{e}/giay-to",
        f"/his/kham/{e}/giay-to/xem?kind=nghi_bhxh",
        f"/his/kham/{e}/giay-to/xem?kind=chuyen_vien",
        "/his/thu-tien",
        f"/his/thu-tien?eid={e}",
        f"/his/bang-ke?eid={e}&kt=1",
        "/his/danh-muc",
        "/his/danh-muc?tab=thuoc",
        "/his/danh-muc?tab=icd",
        "/his/danh-muc?tab=nhan_vien",
        "/his/danh-muc?tab=quy_tac",
        "/his/ho-tro",
        "/thu-nghiem",
        "/thu-nghiem?p=P01",
        "/khao-sat/sus?p=P01",
        "/khao-sat/utaut",
    ]:
        r = client.get(u)
        assert r.status_code == 200, (u, r.status_code)
        assert not re.search(r"(?:\bsrc=|<link[^>]*\bhref=)[\"'](?:https?:)?//", r.text), (
            f"tải tài nguyên ngoài: {u}"
        )
    assert client.get("/his/kham/999999").status_code == 404


def test_assistant_pages(api):
    for u in ["/tro-ly", "/kho-tri-thuc", "/nguon", "/api/health"]:
        r = api.get(u)
        assert r.status_code == 200, (u, r.status_code)
        assert not re.search(r"(?:\bsrc=|<link[^>]*\bhref=)[\"'](?:https?:)?//", r.text), (
            f"tải tài nguyên ngoài: {u}"
        )
        assert "/his/" not in r.text, f"trợ lý không được biết đường dẫn của HIS: {u}"


def test_his_runs_without_assistant(his_mot_minh):
    """TC-TH-02.1: trợ lý tắt, Mini-HIS vẫn khám, thu tiền; nút trợ lý báo chưa sẵn sàng."""
    c = his_mot_minh
    assert c.get("/his/kham").status_code == c.get("/his/thu-tien").status_code == 200
    assert "ok=" in post(c, f"/his/kham/{eid_of(2)}/luu", weight="60")
    r = c.post("/api/ask", json={"question": "Bảng kê báo BK-03 xử lý thế nào?"})
    assert r.status_code == 503 and "chưa sẵn sàng" in r.json()["detail"]


def test_full_visit(client):
    loc = post(
        client,
        "/his/dang-ky",
        full_name="NGƯỜI BỆNH THỬ",
        dob="1990-05-01",
        object_type="bhyt",
        card_no="GD4999900000001",
        valid_from="2026-01-01",
        valid_to="2030-12-31",
        exam=1,
        room=1,
        reason="Ho",
    )
    e = int(re.search(r"/(\d+)\?", loc)[1])
    u = f"/his/kham/{e}"
    post(client, u + "/goi")
    assert "BK-07" in post(client, u + "/luu", action="ket_thuc")
    post(client, u + "/chan-doan", icd="J20.9", is_primary="1")
    with closing(connect()) as c:
        drug = c.execute("SELECT id FROM sim_drug WHERE bhyt_covered=1 AND unit='viên' LIMIT 1").fetchone()[0]
        icd = c.execute("SELECT icd_code FROM sim_diagnosis WHERE encounter_id=?", (e,)).fetchone()
    assert icd, "không thêm được chẩn đoán"
    assert "DT-01" in post(client, u + "/don-thuoc", drug_id=drug, dose="1 viên", times="2")
    assert "DT-02" in post(client, u + "/don-thuoc", drug_id=drug, dose="1 viên", times="2", days="45")
    assert "ok=" in post(client, u + "/don-thuoc", drug_id=drug, dose="1 viên", times="2", days="5")
    assert "NB-01" in post(client, u + "/giay-to", kind="nghi_bhxh", days="31", from_date="2026-12-22")
    assert "ok=" in post(client, u + "/luu", action="ket_thuc", disposition="ke_toa")
    assert not codes(client, e)
    assert "chưa thu" in post(client, f"/his/bang-ke/{e}", action="chot")
    post(client, f"/his/thu-tien/{e}", action="thu")
    with closing(connect()) as c:
        it = c.execute("SELECT id FROM sim_prescription_item WHERE encounter_id=?", (e,)).fetchone()[0]
        rid = c.execute("SELECT id FROM sim_receipt WHERE encounter_id=?", (e,)).fetchone()[0]
    assert "UI-01" in post(client, f"{u}/don-thuoc/{it}", action="xoa")
    assert "ok=" in post(client, f"/his/bang-ke/{e}", action="chot")
    assert "UI-02" in post(client, u + "/luu", action="luu") and "UI-02" in post(
        client, f"/his/phieu-thu/{rid}/huy"
    )
    post(client, f"/his/bang-ke/{e}", action="mo")
    assert "ok=" in post(client, f"/his/phieu-thu/{rid}/huy")


@pytest.mark.parametrize("off", [0, 10])
def test_study_tasks_solvable(client, off):
    """Năm nhiệm vụ của cả hai bộ ca đều chưa đạt lúc đầu và làm được theo đúng HDSD."""
    from minihis.study import TASKS, passed

    T = {t["code"]: t for t in TASKS}

    def ok(code):
        with closing(connect()) as c:
            return passed(c, T[code], T[code]["bn"] + off)

    assert not any(ok(k) for k in T)
    e = eid_of(2 + off)
    assert codes(client, e) == {"BK-03"}
    post(client, f"/his/tiep-don/{e}", object_type="dich_vu")
    assert ok("T1")
    e = eid_of(3 + off)
    with closing(connect()) as c:
        para = c.execute("SELECT id FROM sim_drug WHERE name LIKE 'Paracetamol%'").fetchone()[0]
    d = {"drug_id": para, "dose": "0.5 viên", "times": "3", "days": "3"}
    assert "DT-03" in post(client, f"/his/kham/{e}/don-thuoc", **d)
    post(client, f"/his/kham/{e}/luu", weight="14")
    post(client, f"/his/kham/{e}/don-thuoc", **d)
    assert ok("T2")
    e = eid_of(4 + off)
    assert "BK-04" in codes(client, e)
    with closing(connect()) as c:
        o = c.execute(
            "SELECT o.id,o.receipt_id FROM sim_service_order o JOIN sim_service s ON s.id=o.service_id WHERE encounter_id=? AND bhyt_pay=1 AND bhyt_covered=0",
            (e,),
        ).fetchone()
    assert "UI-01" in post(client, f"/his/kham/{e}/chi-dinh/{o[0]}", action="luu")
    post(client, f"/his/phieu-thu/{o[1]}/huy")
    post(client, f"/his/kham/{e}/chi-dinh/{o[0]}", action="luu", qty=1)
    assert ok("T3")
    e = eid_of(6 + off)
    assert codes(client, e) == {"BK-02"}
    with closing(connect()) as c:
        x = c.execute(
            "SELECT d.id FROM sim_diagnosis d JOIN sim_icd10 i ON i.code=d.icd_code WHERE encounter_id=? AND i.valid_to IS NOT NULL",
            (e,),
        ).fetchone()[0]
        new = c.execute(
            "SELECT code FROM sim_icd10 WHERE name_vi LIKE '%ăng huyết áp%' AND valid_to IS NULL"
        ).fetchone()[0]
    post(client, f"/his/kham/{e}/chan-doan/{x}/xoa")
    post(client, f"/his/kham/{e}/chan-doan", icd=new, is_primary="1")
    assert ok("T4")
    e = eid_of(9 + off)
    assert codes(client, e) == {"BK-05"}
    with closing(connect()) as c:
        ids = [
            r[0]
            for r in c.execute(
                "SELECT id FROM sim_service_order WHERE encounter_id=? AND status='chua_thu'", (e,)
            )
        ]
    for i in ids:
        post(client, f"/his/kham/{e}/chi-dinh/{i}", action="gia")
    post(client, f"/his/thu-tien/{e}", action="thu")
    post(client, f"/his/bang-ke/{e}", action="chot")
    assert ok("T5")


def test_study_flow_and_report(client):
    e = eid_of(2)
    for cond in ("co_tro_ly", "khong_tro_ly"):
        post(client, "/thu-nghiem/bat-dau", p="P01", task="T1", cond=cond)
        page = client.get(f"/his/bang-ke?eid={e}").text
        assert ("assistant.js" in page) == (cond == "co_tro_ly")
        if cond == "co_tro_ly":
            assert client.post("/api/ask", json={"question": "Bảng kê báo BK-03 xử lý thế nào?"}).json()[
                "citations"
            ]
        else:
            assert (
                client.post("/api/ask", json={"question": "Bảng kê báo BK-03 xử lý thế nào?"}).status_code
                == 403
            )
        post(client, "/thu-nghiem/ket-thuc", result="xong")
    post(client, "/khao-sat/sus", p="P01", **{f"s{i}": 5 if i % 2 else 1 for i in range(1, 11)})
    post(client, "/thu-nghiem/dat-lai", p="P01")
    r = online.report(
        *(online.doc_csv(client.get(f"/thu-nghiem/xuat/{k}.csv").text) for k in ("su-kien", "khao-sat"))
    )
    assert (
        r["dieu_kien"]["co_tro_ly"]["n"] == r["dieu_kien"]["khong_tro_ly"]["n"] == 1
        and r["sus"]["trung_binh"] == 100
    )
    assert "participant" in client.get("/thu-nghiem/xuat/su-kien.csv").text


def test_log_has_no_pii(api, tmp_path):
    r = api.post(
        "/api/ask", json={"question": "Bệnh nhân Nguyễn Văn An thẻ GD4444444444444 không chốt được bảng kê"}
    ).json()
    raw = (tmp_path / "log.sqlite").read_bytes().decode("utf-8", "ignore")
    assert "Nguyễn Văn An" not in raw and "4444444444" not in raw and "Nguyễn Văn An" not in r["question"]
    assert api.post("/api/feedback", json={"log_id": r["log_id"], "rating": "huu_ich"}).status_code == 200
    assert api.post("/api/feedback", json={"log_id": "x", "rating": "sai"}).status_code == 404


def test_seed_is_synthetic(client):
    with closing(sqlite3.connect(db_path())) as c:
        assert not c.execute("SELECT COUNT(*) FROM sim_patient WHERE code NOT LIKE 'BN-TEST-%'").fetchone()[0]
        for cccd, phone, addr in c.execute("SELECT cccd_fake,phone_fake,address_fake FROM sim_patient"):
            assert (
                cccd.startswith("999") and phone.startswith("000") and "Giả Lập" in addr
            )  # dải số không tồn tại ngoài đời
        assert all(r[0].startswith("XX") for r in c.execute("SELECT card_no_fake FROM sim_insurance_card"))


def test_stats():
    assert mcnemar([True] * 6, [False] * 6)["p"] == pytest.approx(0.03125)
    assert (
        kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1
        and abs(kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"])) < 1e-9
    )
