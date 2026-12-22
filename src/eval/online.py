"""Kết quả thử nghiệm khả dụng từ Mini-HIS: thời gian, tỷ lệ đạt, SUS. Chạy: python -m src.eval.online"""

from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import datetime
from statistics import mean

from minihis.db import connect

from .stats import paired


def sus(ans: dict[str, int]) -> float:
    """Điểm SUS 0–100: câu lẻ (điểm − 1), câu chẵn (5 − điểm), tổng × 2,5."""
    v = [ans[k] for k in sorted(ans, key=lambda s: int("".join(c for c in s if c.isdigit())))]
    if len(v) != 10:
        raise ValueError("SUS cần đủ 10 câu")
    return 2.5 * sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(v))


def tasks(c: sqlite3.Connection) -> list[dict]:
    """Ghép start cuối cùng trước mỗi end."""
    open_, out = {}, []
    asks = defaultdict(int)
    for r in c.execute("SELECT * FROM sim_task_event ORDER BY ts,id"):
        k = (r["participant"], r["task_code"], r["condition"])
        if r["event"] == "start":
            open_[k], asks[k] = r["ts"], 0
        elif r["event"] == "ask":
            asks[k] += 1
        elif r["event"] == "end" and k in open_:
            s = (datetime.fromisoformat(r["ts"]) - datetime.fromisoformat(open_.pop(k))).total_seconds()
            out.append(
                {
                    "nguoi": k[0],
                    "nhiem_vu": k[1],
                    "dieu_kien": k[2],
                    "giay": s,
                    "ket_qua": r["detail"],
                    "so_cau_hoi": asks[k],
                }
            )
    return out


def report(c: sqlite3.Connection) -> dict:
    t = tasks(c)
    by = {k: [x for x in t if x["dieu_kien"] == k] for k in ("co_tro_ly", "khong_tro_ly")}
    ppl = sorted(
        {x["nguoi"] for x in t if x["dieu_kien"] == "co_tro_ly"}
        & {x["nguoi"] for x in t if x["dieu_kien"] == "khong_tro_ly"}
    )
    avg = lambda k, p: mean(x["giay"] for x in by[k] if x["nguoi"] == p)  # noqa: E731
    s = [sus(json.loads(r["answers"])) for r in c.execute("SELECT answers FROM sim_survey WHERE kind='sus'")]
    return {
        "dieu_kien": {
            k: {
                "n": len(v),
                "giay_tb": mean(x["giay"] for x in v),
                "ty_le_dat": mean(x["ket_qua"] == "dat" for x in v),
            }
            for k, v in by.items()
            if v
        },
        "so_nguoi_du_hai_dieu_kien": len(ppl),
        "wilcoxon_thoi_gian": paired(
            [avg("co_tro_ly", p) for p in ppl], [avg("khong_tro_ly", p) for p in ppl]
        ),
        "sus": {"n": len(s), "trung_binh": mean(s) if s else None},
    }


if __name__ == "__main__":
    with closing(connect()) as db:
        print(json.dumps(report(db), ensure_ascii=False, indent=2))
