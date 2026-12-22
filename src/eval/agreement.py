"""Độ đồng thuận hai người chấm. Chạy: python -m src.eval.agreement phieu_a.csv phieu_b.csv"""

from __future__ import annotations

import csv
import sys

from .stats import boot_ci, kappa

COLS = {
    "dung_sai(dung|mot_phan|sai)": ["sai", "mot_phan", "dung"],
    "trich_dan_dung(co|khong)": ["khong", "co"],
    "bia_dat(co|khong)": ["khong", "co"],
}


def compare(fa: str, fb: str) -> dict:
    a, b = ({r["id"]: r for r in csv.DictReader(open(f, encoding="utf-8-sig"))} for f in (fa, fb))
    out = {}
    for col, order in COLS.items():
        ids = [i for i in a if i in b and a[i][col].strip() in order and b[i][col].strip() in order]
        if not ids:
            out[col] = {"n": 0}
            continue
        x, y = ([t[i][col].strip() for i in ids] for t in (a, b))
        out[col] = {
            "n": len(ids),
            "kappa": kappa(x, y, weights=len(order) > 2, order=order),
            "bat_dong": [i for i, u, v in zip(ids, x, y, strict=True) if u != v],
            "ty_le_a": x.count(order[-1]) / len(x),
            "ktc_a": boot_ci([float(v == order[-1]) for v in x]),
        }
    return out


if __name__ == "__main__":
    for k, v in compare(*sys.argv[1:3]).items():
        print(k, v)
