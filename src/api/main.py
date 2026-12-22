"""Trợ lý RAG chạy thành dịch vụ riêng, cổng 8001 (ADR-0005). Không gọi mã của Mini-HIS. Chỉ lắng nghe 127.0.0.1."""

from __future__ import annotations

import json
import threading
from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from src.common.config import ROOT, kho_dir, load_config
from src.generation.assistant import Assistant, vn

from . import nguon
from .khoa import bang_khoa, don_vi_theo_khoa
from .schemas import HoiV1, PhanHoiV1, tom_tat_ho_so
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


def create_app(
    cfg: dict | None = None,
    assistant: Assistant | None = None,
    store: Store | None = None,
    khoa_api: dict[str, str] | None = None,
) -> FastAPI:
    """khoa_api: khóa → đơn vị; bỏ trống thì đọc TRO_LY_KHOA_<DON_VI> từ biến môi trường hoặc .env."""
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
        yield

    app = FastAPI(title="Trợ lý tri thức AI – HIS/EMR và BHYT", docs_url=None, redoc_url=None, lifespan=life)
    app.state.khoa = khoa_api if khoa_api is not None else bang_khoa(cfg)
    app.mount("/static", StaticFiles(directory=ROOT / "app/static"), name="static")
    app.include_router(nguon.router)
    T = Jinja2Templates(directory=str(ROOT / "app"))

    @app.get("/")
    def home():
        return RedirectResponse("/tro-ly")

    TRA_VE = (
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

    def tra_loi(u: str | None, question: str, as_of, screen: dict | None, session="", dept="", sc="") -> dict:
        tl = bot(u)
        try:
            r = tl.ask(question, as_of, screen)
        except httpx.HTTPError as e:
            raise HTTPException(
                503,
                f"không gọi được Ollama tại {cfg['generation']['base_url']} ({type(e).__name__}). Kiểm tra Ollama đang chạy và đã tải model.",
            ) from e
        r["log_id"] = app.state.store.add(
            r, session, dept, sc, (cfg["version"], tl.index.kb_version, cfg["generation"]["model"])
        )
        return {k: r[k] for k in TRA_VE} | {"kb_version": tl.index.kb_version}

    def doan(u: str | None, chunk_id: str) -> dict:
        ix = bot(u).index
        if chunk_id not in ix.pos:
            raise HTTPException(404, "không tìm thấy đoạn trích")
        c = ix.chunks[ix.pos[chunk_id]]
        m, st = c["meta"], ""
        if m.get("ngay_hieu_luc"):
            st = f"hiệu lực từ {vn(m['ngay_hieu_luc'])}" + (
                f", hết hiệu lực từ {vn(m['ngay_het_hieu_luc'])}" if m["ngay_het_hieu_luc"] else ""
            )
        return {"title": c["title"], "label": c["citation_label"], "content": c["content"], "status": st}

    def phan_hoi(log_id: str, rating: str) -> dict:
        if not app.state.store.feedback(log_id, rating):
            raise HTTPException(404, "không tìm thấy câu trả lời")
        return {"ok": True}

    def suc_khoe(u: str | None) -> dict:
        tl = bot(u)
        return {
            "mode": cfg["mode"],
            "config_version": cfg["version"],
            "don_vi": u or cfg["kb_profile"],
            "kb_version": tl.index.kb_version,
            "chunks": len(tl.index.chunks),
            "dense": cfg["retrieval"]["dense"]["model"],
            "rerank": cfg["retrieval"]["rerank"]["model"],
            "llm": cfg["generation"]["model"],
            "llm_digest": tl.llm.digest() if hasattr(tl.llm, "digest") else "",
            "threshold": cfg["retrieval"]["threshold"],
        }

    # Cho trang /tro-ly và /nguon của chính trợ lý, không cần khóa, chỉ nghe 127.0.0.1.
    # HIS dùng /api/v1. Bỏ /api/ask sau đợt 1 (09_API mục 7).
    @app.post("/api/ask")
    def ask(b: Ask):
        return tra_loi(
            b.don_vi,
            b.question,
            b.as_of_date,
            None,
            b.session_id or "",
            b.dept_code or "",
            b.screen_code or "",
        )

    @app.post("/api/feedback")
    def feedback(b: Feedback):
        return phan_hoi(b.log_id, b.rating)

    @app.get("/api/source/{chunk_id}")
    def source(chunk_id: str, don_vi: str | None = None):
        return doan(don_vi, chunk_id)

    @app.get("/api/health")
    def health(don_vi: str | None = None):
        return suc_khoe(don_vi)

    # API v1 cho HIS (ho-so/09_API.md). Khóa quyết định đơn vị, HIS không tự chọn được kho của HIS khác.
    @app.post("/api/v1/ask")
    def ask_v1(b: HoiV1, u: str = Depends(don_vi_theo_khoa)):
        ctx = b.context
        screen = {"menu_path": ctx.screen_path} if ctx and ctx.screen_path else None
        r = tra_loi(u, b.question, b.as_of_date, screen, sc=(ctx.screen or "") if ctx else "")
        return r | {"record_summary": tom_tat_ho_so(ctx.record if ctx else None)}

    @app.get("/api/v1/source/{chunk_id:path}")
    def source_v1(chunk_id: str, u: str = Depends(don_vi_theo_khoa)):
        return doan(u, chunk_id)

    @app.post("/api/v1/feedback")
    def feedback_v1(b: PhanHoiV1, u: str = Depends(don_vi_theo_khoa)):
        return phan_hoi(b.log_id, b.rating)

    @app.get("/api/v1/health")
    def health_v1(u: str = Depends(don_vi_theo_khoa)):
        return suc_khoe(u)

    @app.get("/tro-ly")
    def tro_ly(request: Request):
        demo = cfg["generation"]["provider"] == "extractive"
        return T.TemplateResponse(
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
