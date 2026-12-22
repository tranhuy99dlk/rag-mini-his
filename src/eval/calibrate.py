"""Chọn ngưỡng từ chối cho từng kho trên tập dev + câu ngoài phạm vi. Chỉ đề xuất, không tự sửa cấu hình (R7, R9)."""

from __future__ import annotations

import argparse
from datetime import date

import numpy as np

from src.common.config import load_config
from src.generation.assistant import Assistant

from .offline import load


def best_threshold(pos: list[float], neg: list[float]) -> dict:
    """Ngưỡng tối đa hóa (tỷ lệ giữ câu trong phạm vi + tỷ lệ chặn câu ngoài phạm vi) / 2."""
    grid = np.round(np.arange(0.0, 1.0001, 0.01), 2)
    sc = [((np.array(pos) >= t).mean() + (np.array(neg) < t).mean()) / 2 for t in grid]
    top = [t for t, s in zip(grid, sc, strict=True) if s >= max(sc) - 1e-9]
    t = float(top[len(top) // 2])
    return {
        "nguong": t,
        "giu_trong_pham_vi": float((np.array(pos) >= t).mean()),
        "chan_ngoai_pham_vi": float((np.array(neg) < t).mean()),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["demo", "real"])
    a = p.parse_args()
    cfg = load_config(a.mode)
    cfg["retrieval"]["threshold"] = {"A": 0.0, "B": 0.0}
    r, t = Assistant(cfg).retriever, date.today()

    def top(q, k):
        return max((h.score for h in r.search(q, t, force_route=k).ranked.get(k, [])[:5]), default=0.0)

    ood = [x["cau_hoi"] for x in load("ood")]
    for k, n in (("A", "thao_tac"), ("B", "bhyt")):
        print(
            k,
            best_threshold(
                [top(x["cau_hoi"], k) for x in load("dev") if x["nhom"] == n], [top(q, k) for q in ood]
            ),
        )
    print("Ghi hai ngưỡng vào config.yaml (threshold) và ADR trước khi chạy tập test.")


if __name__ == "__main__":
    main()
