"""Khóa API cho từng HIS (ho-so/09_API.md mục 7). Khóa nằm ở .env, mỗi đơn vị một biến TRO_LY_KHOA_<DON_VI>.

Khóa xác định HIS nào gọi, và HIS đó chỉ tra được bộ tài liệu của đơn vị mình (YC-TH-01.3).
"""

from __future__ import annotations

import hmac
import os
from pathlib import Path

from fastapi import Header, HTTPException, Request

from src.common.config import ROOT


def ten_bien(don_vi: str) -> str:
    return f"TRO_LY_KHOA_{don_vi.upper()}"


def doc_env(path: Path = ROOT / ".env") -> dict[str, str]:
    """Đọc .env dạng KEY=VALUE, bỏ dòng trống và dòng #. Không cần thêm thư viện."""
    if not path.exists():
        return {}
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.lstrip().startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            out[k.strip()] = v.strip().strip("'\"")
    return out


def bang_khoa(cfg: dict) -> dict[str, str]:
    """khóa → đơn vị. Biến môi trường thắng .env."""
    env = {**doc_env(), **os.environ}
    return {env[ten_bien(u)]: u for u in cfg["don_vi"] if env.get(ten_bien(u))}


def don_vi_theo_khoa(request: Request, x_api_key: str = Header("")) -> str:
    """Dependency của mọi đường dẫn /api/v1: sai hoặc thiếu khóa thì 401."""
    for k, u in request.app.state.khoa.items():
        if x_api_key and hmac.compare_digest(x_api_key.encode(), k.encode()):
            return u
    raise HTTPException(401, "thiếu hoặc sai X-API-Key")
