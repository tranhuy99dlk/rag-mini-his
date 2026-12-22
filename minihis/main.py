"""Mini-HIS chạy thành chương trình riêng, cổng 8000 (ADR-0005, ho-so/09_API.md).

Trình duyệt chỉ nói chuyện với Mini-HIS. Mini-HIS gọi trợ lý ở máy chủ; trợ lý tắt thì HIS vẫn dùng bình thường.
"""

from __future__ import annotations

from contextlib import asynccontextmanager, closing
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import study, web
from .db import connect, db_path
from .ket_noi import KetNoi, TroLyChuaSanSang


class Hoi(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    as_of_date: date | None = None
    screen_code: str | None = Field(None, max_length=20)


class PhanHoi(BaseModel):
    log_id: str = Field(max_length=40)
    rating: Literal["huu_ich", "khong_huu_ich", "sai"]


class Event(BaseModel):
    event: Literal["help_open"]
    screen_code: str = Field("", max_length=20)


def create_app(tro_ly: KetNoi | None = None) -> FastAPI:
    """tro_ly: đầu nối tới trợ lý; None thì Mini-HIS chạy một mình, nút trợ lý báo chưa sẵn sàng."""

    @asynccontextmanager
    async def life(app: FastAPI):
        if not db_path().exists():
            from .seed import seed

            seed()
        yield

    app = FastAPI(title="Mini-HIS", docs_url=None, redoc_url=None, lifespan=life)
    app.state.tro_ly = tro_ly
    web.T.env.globals["tro_ly_url"] = getattr(tro_ly, "url", "")
    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
    app.include_router(web.router)
    app.include_router(study.router)

    def can_tro_ly():
        if app.state.tro_ly is None:
            raise TroLyChuaSanSang("chưa cấu hình đầu nối")
        return app.state.tro_ly

    @app.get("/")
    def home():
        return RedirectResponse("/his/tiep-don")

    @app.post("/api/ask")
    def ask(b: Hoi, request: Request):
        if request.cookies.get("sim_task", "").endswith(
            "|khong_tro_ly"
        ):  # giữ điều kiện đối chứng không bị nhiễm
            raise HTTPException(403, "đang làm nhiệm vụ ở điều kiện không có trợ lý")
        tl = can_tro_ly()
        with closing(connect()) as c:
            role = web.nguoi_dung(c, request)["role"]
        ctx = {"screen": b.screen_code, "screen_path": web.SCREENS.get(b.screen_code or ""), "role": role}
        d = tl.hoi(b.question, b.as_of_date, {k: v for k, v in ctx.items() if v})
        with closing(connect()) as c:  # Mini-HIS tự ghi sự kiện, trợ lý không biết CSDL này
            web.tev(c, request, "ask", "tu_choi" if d["refused"] else "tra_loi")
            c.commit()
        return d

    @app.post("/api/feedback")
    def feedback(b: PhanHoi):
        return can_tro_ly().phan_hoi(b.log_id, b.rating)

    @app.get("/api/source/{chunk_id:path}")
    def source(chunk_id: str):
        return can_tro_ly().nguon(chunk_id)

    @app.post("/api/event")
    def event(b: Event, request: Request):
        with closing(connect()) as c:
            web.tev(c, request, b.event, b.screen_code)
            c.commit()
        return {"ok": True}

    return app


app = create_app(KetNoi.tu_cau_hinh())
