"""LLM giả cố tình sai để kiểm tra lớp chặn."""

import json
import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from src.common.config import load_config
from src.generation import texts
from src.generation.assistant import Assistant
from src.retrieval.index import Index

NOW = date(2026, 12, 22)
Q = "Kê đơn thuốc ngoại trú tối đa bao nhiêu ngày theo thông tư?"


def ask(bot, *drafts, q=Q):
    it = iter(drafts)
    return Assistant(bot.cfg, bot.index, bot.registry, llm=lambda *_: next(it)).ask(q, NOW)


@pytest.mark.parametrize(
    "bad",
    [
        "Tối đa 30 ngày.",
        "Tối đa 30 ngày [B9].",
        "Tối đa 45 ngày [B1].",
        "Theo Thông tư 99/2024/TT-BYT, tối đa 30 ngày [B1].",
    ],
)
def test_bad_answers_blocked(bot, bad):
    a = ask(bot, bad, bad)
    assert a["refused"] and a["answer"] == texts.REFUSAL and not a["citations"] and a["attempts"] == 2


def test_retry_then_ok(bot):
    a = ask(bot, "Tối đa 45 ngày [B1].", "Mỗi thuốc tối đa 30 ngày [B1].")
    assert (
        not a["refused"]
        and a["attempts"] == 2
        and "[26/2025/TT-BYT – Điều" in a["answer"]
        and a["disclaimer"] == texts.DISCLAIMER_BHYT
    )


def test_model_refusal_respected(bot):
    assert ask(bot, "<REFUSE>")["refused"]


def test_out_of_scope_never_calls_llm(bot):
    def boom(*_):
        raise AssertionError("không được gọi LLM")

    assert Assistant(bot.cfg, bot.index, bot.registry, llm=boom).ask(
        "Thời tiết Đà Nẵng ngày mai thế nào?", NOW
    )["refused"]


def test_hybrid_needs_both_sources(bot):
    q = "Bảng kê báo BK-03 thì xử lý thế nào, căn cứ ở đâu?"
    bad = "### Thao tác trên phần mềm\nSửa thẻ [A1].\n### Căn cứ pháp lý\nTheo quy định."
    assert ask(bot, bad, bad, q=q)["refused"]


def test_ollama_http(chunks):
    """Cấu hình chính thức nói chuyện đúng giao thức Ollama (máy chủ giả lập)."""
    seen = []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, b))
            if self.path == "/api/embed":
                r = {"embeddings": [[float(len(t) % 7 + 1), float(len(t) % 11 + 1), 1.0] for t in b["input"]]}
            else:
                r = {"message": {"content": "<think>nháp 999</think>Mỗi thuốc tối đa 30 ngày [B1]."}}
            d = json.dumps(r).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(d)

        def log_message(self, *_):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        c = load_config("real")
        c["generation"]["base_url"] = f"http://127.0.0.1:{srv.server_port}"
        c["retrieval"]["rerank"] = {
            "enabled": True,
            "provider": "lexical",
            "model": "x",
            "candidates": 20,
            "top_k": 5,
        }
        c["retrieval"]["threshold"] = {"A": 0.3, "B": 0.3}
        a = Assistant(
            c,
            Index(
                c,
                [x for x in chunks if x["kho"] == "A" or x["meta"]["so_van_ban"] == "26/2025/TT-BYT"],
                "t",
                cache=False,
            ),
        ).ask(Q, NOW)
    finally:
        srv.shutdown()
    assert not a["refused"] and "999" not in a["answer"]
    body = next(b for p, b in seen if p == "/api/chat")
    assert (
        body["model"] == "qwen3.5:9b"
        and body["stream"] is False
        and body["think"] is False
        and "NGỮ CẢNH" in body["messages"][1]["content"]
    )


def test_uncalibrated_config_refuses_to_start():
    with pytest.raises(SystemExit, match="ngưỡng"):
        Assistant(load_config("real"))
