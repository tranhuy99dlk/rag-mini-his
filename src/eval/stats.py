"""Thống kê: khoảng tin cậy bootstrap, McNemar chính xác, Cohen's kappa, Wilcoxon bắt cặp."""

from __future__ import annotations

import numpy as np
from scipy import stats


def boot_ci(x: list[float], n: int = 2000, seed: int = 42) -> tuple[float, float]:
    a = np.asarray(x, float)
    if not len(a):
        return (float("nan"),) * 2
    m = np.random.default_rng(seed).choice(a, (n, len(a))).mean(1)
    return float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def mcnemar(a: list[bool], b: list[bool]) -> dict:
    """a, b: đúng/sai của hai cấu hình trên cùng bộ câu hỏi."""
    n10 = sum(x and not y for x, y in zip(a, b, strict=True))
    n01 = sum(y and not x for x, y in zip(a, b, strict=True))
    p = 1.0 if n10 + n01 == 0 else float(stats.binomtest(n10, n10 + n01, 0.5).pvalue)
    return {"chi_a_dung": n10, "chi_b_dung": n01, "p": p}


def kappa(x: list[str], y: list[str], weights: bool = False, order: list[str] | None = None) -> float:
    labs = order or sorted(set(x) | set(y))
    k = len(labs)
    o = np.zeros((k, k))
    for i, j in zip(x, y, strict=True):
        o[labs.index(i), labs.index(j)] += 1
    o /= o.sum()
    e = np.outer(o.sum(1), o.sum(0))
    i, j = np.indices((k, k))
    w = (i - j) ** 2 if weights else (i != j).astype(float)
    return 1.0 if not (w * e).sum() else float(1 - (w * o).sum() / (w * e).sum())


def paired(a: list[float], b: list[float]) -> dict:
    d = np.asarray(a, float) - np.asarray(b, float)
    if len(d) < 6 or not d.any():
        return {"n": len(d), "p": None, "ghi_chu": "quá ít cặp để kiểm định"}
    r = stats.wilcoxon(d)
    return {"n": len(d), "trung_vi_chenh": float(np.median(d)), "p": float(r.pvalue)}
