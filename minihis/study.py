"""Thử nghiệm khả dụng cục bộ: thứ tự đối trọng, bấm giờ, tự kiểm kết quả, SUS và UTAUT rút gọn."""

from __future__ import annotations

import csv
import io
import json
import re
from contextlib import closing
from datetime import datetime
from pathlib import Path

import yaml
from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse

from . import rules
from .db import connect
from .web import go, page, tev, workday

router = APIRouter()
HERE = Path(__file__).parent / "tasks"
TASKS = yaml.safe_load((HERE / "tasks.yaml").read_text(encoding="utf-8"))["tasks"]
SURVEYS = yaml.safe_load((HERE / "surveys.yaml").read_text(encoding="utf-8"))


def plan(participant: str) -> list[dict]:
    """Đối trọng 2×2: thứ tự điều kiện và cặp (điều kiện, bộ ca) xoay theo số thứ tự người tham gia."""
    n = int(re.sub(r"\D", "", participant) or 0)
    conds = ["co_tro_ly", "khong_tro_ly"] if n % 2 else ["khong_tro_ly", "co_tro_ly"]
    sets = [1, 2] if (n // 2) % 2 else [2, 1]
    k = n % len(TASKS)
    order = TASKS[k:] + TASKS[:k]
    return [
        {
            "cond": c,
            "set": s,
            "tasks": [
                t | {"n": t["bn"] + 10 * (s - 1), "text": t["text"].format(n=t["bn"] + 10 * (s - 1))}
                for t in order
            ],
        }
        for c, s in zip(conds, sets, strict=True)
    ]


def passed(c, task: dict, n: int) -> bool:
    e = c.execute(
        "SELECT e.id FROM sim_encounter e JOIN sim_patient p ON p.id=e.patient_id WHERE p.code=? AND e.visit_date=? ORDER BY e.id LIMIT 1",
        (f"BN-TEST-{n:04}", workday(c)),
    ).fetchone()
    if not e:
        return False
    if task["check"] == "no_claim_error":
        return not rules.check_claim(c, e[0])
    return bool(c.execute(task["check"], {"eid": e[0]}).fetchone()[0])


@router.get("/thu-nghiem")
def index(request: Request, p: str = ""):
    p = re.sub(r"[^A-Za-z0-9]", "", p).upper()[:8]
    with closing(connect()) as c:
        done = (
            {
                (r["task_code"], r["condition"]): r["detail"]
                for r in c.execute("SELECT * FROM sim_task_event WHERE participant=? AND event='end'", (p,))
            }
            if p
            else {}
        )
        return page(
            request, "thu_nghiem.html", "", c, p=p, plan=plan(p) if p else [], done=done, surveys=SURVEYS
        )


@router.post("/thu-nghiem/bat-dau")
def start(request: Request, p: str = Form(...), task: str = Form(...), cond: str = Form(...)):
    t = next(x for x in TASKS if x["code"] == task)
    request.cookies["sim_task"] = f"{p}|{task}|{cond}"
    with closing(connect()) as c:
        tev(c, request, "start")
        c.commit()
    r = RedirectResponse(t["start"], 303)
    r.set_cookie("sim_task", f"{p}|{task}|{cond}", samesite="lax")
    return r


@router.post("/thu-nghiem/ket-thuc")
def end(request: Request, result: str = Form(...)):
    cur = request.cookies.get("sim_task", "")
    if cur.count("|") != 2:
        return go("/thu-nghiem")
    p, code, cond = cur.split("|")
    b = next(x for x in plan(p) if x["cond"] == cond)
    t = next(x for x in b["tasks"] if x["code"] == code)
    with closing(connect()) as c:
        ok = result == "xong" and passed(c, t, t["n"])
        tev(c, request, "end", "dat" if ok else "khong_dat" if result == "xong" else "bo_qua")
        c.commit()
    r = go(f"/thu-nghiem?p={p}", ok=f"Đã ghi nhận nhiệm vụ {code}.")
    r.delete_cookie("sim_task")
    return r


@router.post("/thu-nghiem/dat-lai")
def reset(p: str = Form("")):
    from .seed import seed

    seed()
    return go(
        f"/thu-nghiem?p={p}", ok="Đã đặt lại ca bệnh giả lập. Dữ liệu thử nghiệm đã ghi được giữ nguyên."
    )


@router.get("/khao-sat/{kind}")
def survey(request: Request, kind: str, p: str = ""):
    with closing(connect()) as c:
        return page(request, "khao_sat.html", "", c, kind=kind, s=SURVEYS[kind], p=p)


@router.post("/khao-sat/{kind}")
async def survey_post(request: Request, kind: str):
    f = await request.form()
    p, items = str(f.get("p", "")).upper()[:8], SURVEYS[kind]["items"]
    ans = {i["id"]: int(f[i["id"]]) for i in items if str(f.get(i["id"], "")).isdigit()}
    if not p or len(ans) < len(items):
        return go(f"/khao-sat/{kind}?p={p}", err="Cần nhập mã người tham gia và trả lời đủ các câu.")
    with closing(connect()) as c:
        c.execute("DELETE FROM sim_survey WHERE participant=? AND kind=?", (p, kind))
        c.execute(
            "INSERT INTO sim_survey(participant,kind,answers,created_at) VALUES(?,?,?,?)",
            (p, kind, json.dumps(ans), datetime.now().isoformat(timespec="seconds")),
        )
        c.commit()
    return go(f"/thu-nghiem?p={p}", ok="Đã lưu phiếu khảo sát.")


XUAT = {"su-kien": "sim_task_event", "khao-sat": "sim_survey", "yeu-cau": "sim_support_ticket"}
THU_MUC_XUAT = Path(__file__).resolve().parents[1] / "data/runtime/thu_nghiem"


def bang_csv(what: str) -> str:
    """Một bảng thử nghiệm dạng CSV có BOM, mở được bằng Excel. Bộ đánh giá đọc file này, không đọc CSDL."""
    with closing(connect()) as c:
        cur = c.execute(f"SELECT * FROM {XUAT[what]}")
        b = io.StringIO()
        w = csv.writer(b)
        w.writerow([d[0] for d in cur.description])
        w.writerows(cur.fetchall())
    return "\ufeff" + b.getvalue()


@router.get("/thu-nghiem/xuat/{what}.csv")
def export(what: str):
    if what not in XUAT:
        raise HTTPException(404, "không có bảng này")
    return PlainTextResponse(
        bang_csv(what),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={what}.csv"},
    )


if __name__ == "__main__":  # make online: xuất ra data/runtime/thu_nghiem/ rồi src.eval.online đọc
    THU_MUC_XUAT.mkdir(parents=True, exist_ok=True)
    for k in XUAT:
        (THU_MUC_XUAT / f"{k}.csv").write_text(bang_csv(k), encoding="utf-8")
    print(f"Đã xuất {', '.join(XUAT)} vào {THU_MUC_XUAT}")
