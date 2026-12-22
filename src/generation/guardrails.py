"""Kiểm tra câu trả lời của LLM trước khi hiển thị: trích dẫn, số hiệu văn bản, con số (P3, P4)."""

from __future__ import annotations

import re

from src.common.text_norm import full_doc_numbers, nfc

CITE = re.compile(r"\[\[?\s*([AB]\d{1,2}(?:\s*[,;]\s*[AB]\d{1,2})*)\s*\]?\]")
NUM = re.compile(r"(?<![\w/.,-])\d+(?:[.,]\d+)*(?![\w/])")


def source_ids(hits: list) -> dict[str, object]:
    """Gán mã [A1], [B1]… cho từng đoạn ngữ cảnh. LLM không bao giờ tự viết số hiệu trích dẫn (ADR-0002)."""
    out, n = {}, {"A": 0, "B": 0}
    for h in hits:
        k = h.chunk["kho"]
        n[k] += 1
        out[f"{k}{n[k]}"] = h
    return out


def cited(text: str) -> list[str]:
    return list(dict.fromkeys(x for m in CITE.finditer(text) for x in re.split(r"\s*[,;]\s*", m[1])))


def check(draft: str, ids: dict[str, object], question: str, cfg: dict) -> tuple[bool, str]:
    """Trả về (hợp lệ, lý do bị loại)."""
    used = cited(draft)
    if not used:
        return False, "không có mã nguồn nào"
    if bad := [x for x in used if x not in ids]:
        return False, f"mã nguồn không tồn tại: {', '.join(bad)}"
    khos = {x[0] for x in ids}
    if khos == {"A", "B"} and "### " in draft and {x[0] for x in used} != khos:
        return False, "câu hỏi lai phải dẫn cả nguồn A và nguồn B"
    ctx = nfc("\n".join(h.chunk["title"] + "\n" + h.chunk["content"] for h in ids.values()) + "\n" + question)
    body = CITE.sub(" ", nfc(draft))
    if cfg["guardrails"]["check_doc_refs"]:
        known = set(full_doc_numbers(ctx))
        if bad := [d for d in full_doc_numbers(body) if d not in known]:
            return False, f"số hiệu văn bản không có trong ngữ cảnh: {', '.join(bad)}"
    if cfg["guardrails"]["check_numbers"]:
        norm = lambda s: s.lstrip("0") or "0"  # noqa: E731
        nums = {norm(x) for x in NUM.findall(ctx)} | {norm(x) for x in re.findall(r"\d+", ctx)}
        lines = [re.sub(r"^\s*(?:\d+[.)]|[-*])\s+", "", ln) for ln in body.splitlines()]  # bỏ số thứ tự bước
        if bad := sorted({x for ln in lines for x in NUM.findall(ln) if norm(x) not in nums}):
            return False, f"con số không có trong ngữ cảnh: {', '.join(bad)}"
    return True, ""


def render(draft: str, ids: dict[str, object]) -> tuple[str, list[dict]]:
    """Đổi [A1] thành nhãn trích dẫn chính thức và trả về danh sách nguồn đã dùng."""
    used = [x for x in cited(draft) if x in ids]
    text = CITE.sub(
        lambda m: " ".join(ids[x].chunk["citation_label"] for x in re.split(r"\s*[,;]\s*", m[1]) if x in ids),
        draft,
    )
    cits = [
        {
            "id": x,
            "chunk_id": ids[x].chunk["chunk_id"],
            "kho": x[0],
            "label": ids[x].chunk["citation_label"],
            "title": ids[x].chunk["title"],
            "score": round(ids[x].score, 3),
        }
        for x in used
    ]
    return text.strip(), cits
