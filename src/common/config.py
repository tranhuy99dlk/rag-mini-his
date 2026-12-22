"""Đọc config.yaml: phần chung + phần của chế độ đang chọn (mode). Thứ tự ưu tiên: tham số hàm, biến MODE, rồi file."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def kho_dir(don_vi: str) -> Path:
    """Nơi để kho đã nạp của một đơn vị. Kiểm thử đổi bằng biến KHO_DIR để không đụng kho thật."""
    return Path(os.environ.get("KHO_DIR") or ROOT / "data/processed") / don_vi


def deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(mode: str | None = None, **over) -> dict:
    """over: ghi đè tạm khi thí nghiệm, ví dụ load_config(retrieval={"rerank": {"enabled": False}})."""
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    modes = cfg.pop("modes")
    mode = mode or os.environ.get("MODE") or cfg["mode"]
    if mode not in modes:
        raise SystemExit(f"mode '{mode}' không có trong config.yaml. Chọn một trong: {', '.join(modes)}")
    return deep_merge(deep_merge(cfg, modes[mode]), over) | {"mode": mode}


def config_hash(cfg: dict) -> str:
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
