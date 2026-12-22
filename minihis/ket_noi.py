"""Đầu nối Mini-HIS → trợ lý qua API v1 (ho-so/09_API.md).

Khóa nằm ở máy chủ Mini-HIS, không bao giờ xuống trang web. Mini-HIS không import mã của trợ lý; chỉ nói chuyện qua HTTP.
"""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path
from urllib.parse import quote

import httpx
import yaml
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parents[1]


class TroLyChuaSanSang(HTTPException):
    """Trợ lý tắt, chưa có khóa, hoặc model chưa chạy: báo người dùng, không chặn công việc (09_API mục 2, lỗi 503)."""

    def __init__(self, ly_do: str):
        super().__init__(503, f"Trợ lý chưa sẵn sàng ({ly_do}). Mini-HIS vẫn dùng bình thường.")


def _doc_env(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.lstrip().startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            out[k.strip()] = v.strip().strip("'\"")
    return out


class KetNoi:
    def __init__(self, url: str, khoa: str, timeout: float = 200, client: httpx.Client | None = None):
        """client: để kiểm thử truyền TestClient của trợ lý vào, chạy trong một tiến trình, không mở mạng."""
        self.url, self.khoa, self.timeout, self.client = url.rstrip("/"), khoa, timeout, client

    @classmethod
    def tu_cau_hinh(cls) -> KetNoi:
        th = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))["tich_hop"]
        ten = f"TRO_LY_KHOA_{th['his_don_vi'].upper()}"
        khoa = os.environ.get(ten) or _doc_env(ROOT / ".env").get(ten, "")
        return cls(th["tro_ly_url"], khoa, th["timeout_s"])

    def _goi(self, method: str, path: str, **kw) -> dict:
        if not self.khoa:
            raise TroLyChuaSanSang("chưa có khóa trong .env, chạy make khoa")
        h = {"X-API-Key": self.khoa}
        try:
            if self.client is not None:
                r = self.client.request(method, self.url + path, headers=h, **kw)
            else:
                with httpx.Client(timeout=self.timeout, trust_env=False) as c:
                    r = c.request(method, self.url + path, headers=h, **kw)
        except httpx.HTTPError as e:
            raise TroLyChuaSanSang(f"không kết nối được {self.url}") from e
        try:
            d = r.json()
        except ValueError:
            d = {"detail": r.text[:200]}
        if r.status_code == 401:
            raise TroLyChuaSanSang("khóa không đúng, báo quản trị")
        if r.status_code == 503:
            raise TroLyChuaSanSang(d.get("detail", "model chưa chạy"))
        if r.status_code != 200:
            raise HTTPException(r.status_code, d.get("detail", "trợ lý báo lỗi"))
        return d

    def hoi(self, question: str, as_of: date | None, context: dict | None) -> dict:
        body: dict = {"question": question}
        if as_of:
            body["as_of_date"] = as_of.isoformat()
        if context:
            body["context"] = context
        return self._goi("POST", "/api/v1/ask", json=body)

    def nguon(self, chunk_id: str) -> dict:
        return self._goi("GET", "/api/v1/source/" + quote(chunk_id, safe=""))

    def phan_hoi(self, log_id: str, rating: str) -> dict:
        return self._goi("POST", "/api/v1/feedback", json={"log_id": log_id, "rating": rating})
