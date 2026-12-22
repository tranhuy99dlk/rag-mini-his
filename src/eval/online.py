"""Kết quả thử nghiệm khả dụng: thời gian, tỷ lệ đạt, SUS. Chạy: make online.

Đọc file CSV mà Mini-HIS xuất (`python -m minihis.study`), không đọc CSDL của Mini-HIS (ho-so/09_API.md mục 5).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

from src.common.config import ROOT

from .stats import paired

THU_MUC = ROOT / "data/runtime/thu_nghiem"


def doc_csv(text: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))


def sus(ans: dict[str, int]) -> float:
    """Điểm SUS 0–100: câu lẻ (điểm − 1), câu chẵn (5 − điểm), tổng × 2,5."""
    v = [ans[k] for k in sorted(ans, key=lambda s: int("".join(c for c in s if c.isdigit())))]
    if len(v) != 10:
        raise ValueError("SUS cần đủ 10 câu")
    return 2.5 * sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(v))


def tasks(su_kien: list[dict]) -> list[dict]:
    """Ghép start cuối cùng trước mỗi end."""
    open_, out = {}, []
    asks = defaultdict(int)
    for r in sorted(su_kien, key=lambda r: (r["ts"], int(r["id"]))):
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


def report(su_kien: list[dict], khao_sat: list[dict]) -> dict:
    t = tasks(su_kien)
    by = {k: [x for x in t if x["dieu_kien"] == k] for k in ("co_tro_ly", "khong_tro_ly")}
    ppl = sorted(
        {x["nguoi"] for x in t if x["dieu_kien"] == "co_tro_ly"}
        & {x["nguoi"] for x in t if x["dieu_kien"] == "khong_tro_ly"}
    )
    avg = lambda k, p: mean(x["giay"] for x in by[k] if x["nguoi"] == p)  # noqa: E731
    s = [sus(json.loads(r["answers"])) for r in khao_sat if r["kind"] == "sus"]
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
    a = argparse.ArgumentParser()
    a.add_argument("--thu-muc", type=Path, default=THU_MUC)
    d = a.parse_args().thu_muc
    f = {k: d / f"{k}.csv" for k in ("su-kien", "khao-sat")}
    if not all(x.exists() for x in f.values()):
        raise SystemExit(f"Chưa có {f['su-kien']}. Xuất từ Mini-HIS trước: python -m minihis.study")
    r = report(*(doc_csv(x.read_text(encoding="utf-8")) for x in f.values()))
    print(json.dumps(r, ensure_ascii=False, indent=2))
