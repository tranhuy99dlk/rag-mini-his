"""Nhãn nguồn chuẩn ↔ chunk. Nhãn gắn với quy trình / điều khoản nên không đổi khi đổi cách cắt chunk."""

from __future__ import annotations

from src.common.text_norm import canon_doc_no


def match(anchor: str, chunk: dict) -> bool:
    m = chunk["meta"]
    if anchor.startswith("DV:"):  # tài liệu đơn vị: DV:<mã tài liệu>|<mục>
        return anchor[3:] in m.get("qt_codes", [])
    if "|" not in anchor:
        return chunk["kho"] == "A" and anchor in m.get("qt_codes", [])
    so, where, part = anchor.split("|")
    if chunk["kho"] != "B" or canon_doc_no(m["so_van_ban"]) != canon_doc_no(so):
        return False
    if where.startswith("Điều "):
        return m["dieu"] == where[5:] and (not part or not m["khoan"] or part in m["khoan"])
    return m["phu_luc"] == where and (not part or part in m.get("chi_tieu", []))


def first_rank(anchors: list[str], chunks: list[dict]) -> int | None:
    return next((i for i, c in enumerate(chunks, 1) if any(match(a, c) for a in anchors)), None)
