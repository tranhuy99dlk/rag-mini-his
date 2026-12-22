"""Tạo khóa API cho từng đơn vị trong config.yaml, ghi vào .env (đã nằm trong .gitignore). Khóa đã có thì giữ nguyên."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".env"

don_vi = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))["don_vi"]
co = ENV.read_text(encoding="utf-8") if ENV.exists() else ""
moi = [
    f"TRO_LY_KHOA_{u.upper()}={secrets.token_urlsafe(24)}"
    for u in don_vi
    if f"TRO_LY_KHOA_{u.upper()}=" not in co
]
if moi:
    ENV.write_text(
        co + ("" if not co or co.endswith("\n") else "\n") + "\n".join(moi) + "\n", encoding="utf-8"
    )
    os.chmod(ENV, 0o600)
    print(f"Đã tạo {len(moi)} khóa trong .env cho: {', '.join(x.split('=')[0] for x in moi)}")
