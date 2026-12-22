"""Ứng dụng web: API trợ lý + trang trợ lý + Mini-HIS. Chỉ lắng nghe 127.0.0.1 theo mặc định."""

from __future__ import annotations

import json
import threading
from contextlib import asynccontextmanager, closing
from datetime import date
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from minihis import study, web
from minihis.db import connect, db_path
from src.common.config import ROOT, kho_dir, load_config
from src.generation.assistant import Assistant, vn

from . import nguon
from .store import Store


class Ask(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    as_of_date: date | None = None
    screen_code: str | None = Field(None, max_length=20)
    dept_code: str | None = Field(None, max_length=20)
    session_id: str | None = Field(None, max_length=40)
    don_vi: str | None = Field(None, max_length=20)


class Feedback(BaseModel):
    log_id: str
    rating: Literal["huu_ich", "khong_huu_ich", "sai"]


class Event(BaseModel):
    event: Literal["help_open"]
    screen_code: str = ""


def create_app(
    cfg: dict | None = None, assistant: Assistant | None = None, store: Store | None = None
) -> FastAPI:
    cfg = cfg or load_config()
    khoa = threading.Lock()

    def bot(don_vi: str | None = None) -> Assistant:
        """Mỗi đơn vị một trợ lý, nạp khi được hỏi lần đầu."""
        u = don_vi or cfg["kb_profile"]
        if u not in cfg["don_vi"]:
            raise HTTPException(404, f"đơn vị '{u}' chưa khai báo trong config.yaml")
        with khoa:
            if u not in app.state.bots:
                if not (kho_dir(u) / "manifest.json").exists():
                    raise HTTPException(
                        409,
                        f"{cfg['don_vi'][u]} chưa có tài liệu. Vào trang Nguồn tài liệu để nhập, duyệt rồi bấm Áp dụng.",
                    )
                app.state.bots[u] = Assistant(cfg | {"kb_profile": u})
            return app.state.bots[u]

    def manifest(u: str) -> dict:
        p = kho_dir(u) / "manifest.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    @asynccontextmanager
    async def life(app: FastAPI):
        app.state.cfg, app.state.manifest, app.state.bots = (
            cfg,
            manifest,
            {cfg["kb_profile"]: assistant or Assistant(cfg)},
        )
        app.state.store = store or Store()
        app.state.store.purge(cfg["logging"]["retention_days"])
        if not db_path().exists():
            from minihis.seed import seed

            seed()
        yield

    app = FastAPI(title="Trợ lý tri thức AI – HIS/EMR và BHYT", docs_url=None, redoc_url=None, lifespan=life)
    app.mount("/static", StaticFiles(directory=ROOT / "app/static"), name="static")
    app.include_router(web.router)
    app.include_router(study.router)
    app.include_router(nguon.router)

    @app.get("/")
    def home():
        return RedirectResponse("/his/tiep-don")

    @app.post("/api/ask")
    def ask(b: Ask, request: Request):
        if request.cookies.get("sim_task", "").endswith(
            "|khong_tro_ly"
        ):  # giữ điều kiện đối chứng không bị nhiễm
            raise HTTPException(403, "đang làm nhiệm vụ ở điều kiện không có trợ lý")
        tl = bot(b.don_vi)
        screen = {"menu_path": web.SCREENS[b.screen_code]} if b.screen_code in web.SCREENS else None
        try:
            r = tl.ask(b.question, b.as_of_date, screen)
        except httpx.HTTPError as e:
            raise HTTPException(
                503,
                f"không gọi được Ollama tại {cfg['generation']['base_url']} ({type(e).__name__}). Kiểm tra Ollama đang chạy và đã tải model.",
            ) from e
        r["log_id"] = app.state.store.add(
            r,
            b.session_id or "",
            b.dept_code or "",
            b.screen_code or "",
            (cfg["version"], tl.index.kb_version, cfg["generation"]["model"]),
        )
        with closing(connect()) as c:
            web.tev(c, request, "ask", "tu_choi" if r["refused"] else "tra_loi")
            c.commit()
        return {
            k: r[k]
            for k in (
                "log_id",
                "question",
                "answer",
                "citations",
                "refused",
                "route",
                "as_of_date",
                "disclaimer",
                "warnings",
                "latency_ms",
            )
        }

    @app.post("/api/feedback")
    def feedback(b: Feedback):
        if not app.state.store.feedback(b.log_id, b.rating):
            raise HTTPException(404, "không tìm thấy câu trả lời")
        return {"ok": True}

    @app.post("/api/event")
    def event(b: Event, request: Request):
        with closing(connect()) as c:
            web.tev(c, request, b.event, b.screen_code)
            c.commit()
        return {"ok": True}

    @app.get("/api/source/{chunk_id}")
    def source(chunk_id: str, don_vi: str | None = None):
        ix = bot(don_vi).index
        if chunk_id not in ix.pos:
            raise HTTPException(404, "không tìm thấy đoạn trích")
        c = ix.chunks[ix.pos[chunk_id]]
        m, st = c["meta"], ""
        if m.get("ngay_hieu_luc"):
            st = f"hiệu lực từ {vn(m['ngay_hieu_luc'])}" + (
                f", hết hiệu lực từ {vn(m['ngay_het_hieu_luc'])}" if m["ngay_het_hieu_luc"] else ""
            )
        return {"title": c["title"], "label": c["citation_label"], "content": c["content"], "status": st}

    @app.get("/api/health")
    def health(don_vi: str | None = None):
        tl = bot(don_vi)
        return {
            "mode": cfg["mode"],
            "config_version": cfg["version"],
            "don_vi": don_vi or cfg["kb_profile"],
            "kb_version": tl.index.kb_version,
            "chunks": len(tl.index.chunks),
            "dense": cfg["retrieval"]["dense"]["model"],
            "rerank": cfg["retrieval"]["rerank"]["model"],
            "llm": cfg["generation"]["model"],
            "llm_digest": tl.llm.digest() if hasattr(tl.llm, "digest") else "",
            "threshold": cfg["retrieval"]["threshold"],
        }

    @app.get("/tro-ly")
    def tro_ly(request: Request):
        demo = cfg["generation"]["provider"] == "extractive"
        return web.T.TemplateResponse(
            request,
            "tro_ly.html",
            {
                "don_vi": cfg["don_vi"],
                "mac_dinh": cfg["kb_profile"],
                "status": "Chế độ chạy thử: chưa dùng LLM, trả nguyên văn đoạn tìm được"
                if demo
                else f"Chạy cục bộ, mô hình {cfg['generation']['model']}",
            },
        )

    @app.get("/kho-tri-thuc")
    def kho():
        return RedirectResponse("/nguon")

    return app


app = create_app()
