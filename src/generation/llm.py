"""Bộ sinh câu trả lời: Ollama (LLM cục bộ) hoặc trích nguyên văn (không LLM)."""

from __future__ import annotations

import re

from src.common.text_norm import best_section

from . import texts


def build_user_prompt(question: str, ids: dict) -> str:
    ctx = "\n\n".join(f"[{k}] {h.chunk['citation_label']}\n{h.chunk['content']}" for k, h in ids.items())
    return f"NGỮ CẢNH\n{ctx}\n\nCÂU HỎI\n{question}"


class OllamaLLM:
    def __init__(self, g: dict):
        self.g = g

    def __call__(self, question: str, ids: dict, why: str = "") -> str:
        import httpx

        g = self.g
        body = {
            "model": g["model"],
            "stream": False,
            "think": g["think"],
            "messages": [
                {"role": "system", "content": texts.SYSTEM + (texts.STRICT.format(why=why) if why else "")},
                {"role": "user", "content": build_user_prompt(question, ids)},
            ],
            "options": {
                "temperature": g["temperature"],
                "seed": g["seed"],
                "num_ctx": g["num_ctx"],
                "num_predict": g["num_predict"],
            },
        }
        with httpx.Client(timeout=g["timeout_s"], trust_env=False) as c:
            r = c.post(f"{g['base_url']}/api/chat", json=body)
            r.raise_for_status()
        out = r.json()["message"]["content"]
        return re.sub(r"<think>.*?</think>", "", out, flags=re.S).strip()

    def digest(self) -> str:
        import httpx

        try:
            with httpx.Client(timeout=5, trust_env=False) as c:
                for m in c.get(f"{self.g['base_url']}/api/tags").json().get("models", []):
                    if m.get("name") == self.g["model"]:
                        return m.get("digest", "")[:12]
            return "chưa pull model"
        except httpx.HTTPError:
            return "không kết nối được Ollama"


class ExtractiveLLM:
    """Không sinh chữ mới: trả nguyên văn đoạn tốt nhất của mỗi kho. Dùng làm mốc so sánh và khi chưa có Ollama."""

    def __call__(self, question: str, ids: dict, why: str = "") -> str:
        out = []
        both = {k[0] for k in ids} == {"A", "B"}
        for kho, title in (("A", texts.H_A), ("B", texts.H_B)):
            k = f"{kho}1"
            if k not in ids:
                continue
            c = ids[k].chunk
            lines = (best_section(question, c["content"]) if kho == "A" else c["content"]).split("\n")
            title_c = lines[0] if kho == "A" else c["title"]
            body = "\n".join(lines[2 if kho == "B" else 1 :])
            words = body.split(" ")
            if len(words) > 260:
                body = " ".join(words[:260]) + " …"
            out.append((f"### {title}\n" if both else "") + f"**{title_c}**\n{body}\n[{k}]")
        return "\n\n".join(out) or "<REFUSE>"

    def digest(self) -> str:
        return "extractive"


def make_llm(cfg: dict):
    g = cfg["generation"]
    return {"ollama": OllamaLLM, "extractive": lambda _: ExtractiveLLM()}[g["provider"]](g)
