"""Hiệu lực văn bản: lọc theo ngày tra cứu (P5) và phát hiện dẫn chiếu tới văn bản đã hết hiệu lực."""

from __future__ import annotations

from datetime import date

from src.common.text_norm import canon_doc_no, full_doc_numbers


def in_force(meta: dict, as_of: date) -> bool:
    """Văn bản (và đoạn) có hiệu lực tại ngày as_of. ngay_het_hieu_luc là ngày ĐẦU TIÊN không còn hiệu lực."""
    iso = as_of.isoformat()
    if meta.get("loai_van_ban") == "HDSD" and not meta.get(
        "ngay_hieu_luc"
    ):  # hướng dẫn phần mềm đi theo phiên bản, không có ngày hiệu lực
        return not (meta.get("ngay_het_hieu_luc") and meta["ngay_het_hieu_luc"] <= iso)
    if meta.get("trang_thai_hieu_luc") == "het_hieu_luc" and not meta.get("ngay_het_hieu_luc"):
        return False
    if not meta.get("ngay_hieu_luc") or meta["ngay_hieu_luc"] > iso:
        return False
    if meta.get("ngay_het_hieu_luc") and meta["ngay_het_hieu_luc"] <= iso:
        return False
    if meta.get("chunk_hieu_luc_tu") and meta["chunk_hieu_luc_tu"] > iso:
        return False
    return not (meta.get("chunk_hieu_luc_den") and meta["chunk_hieu_luc_den"] <= iso)


class Registry:
    """Tra cứu sổ đăng ký theo số hiệu."""

    def __init__(self, rows: list[dict]):
        self.rows = rows
        self.by_key = {r["key"]: r for r in rows}

    def get(self, so: str) -> dict | None:
        return self.by_key.get(canon_doc_no(so))

    def successor(self, so: str, as_of: date) -> dict | None:
        """Đi theo chuỗi thay thế tới văn bản có hiệu lực tại as_of (nếu sổ có ghi)."""
        seen, r = set(), self.get(so)
        while r and r["key"] not in seen:
            seen.add(r["key"])
            if in_force(r, as_of):
                return r
            r = self.get(r["bi_thay_the_boi"]) if r.get("bi_thay_the_boi") else None
        return None

    def stale_refs(self, text: str, as_of: date, exclude: set[str] = frozenset()) -> list[dict]:
        """Các văn bản được NHẮC TỚI trong text nhưng đã hết hiệu lực tại as_of theo sổ đăng ký."""
        out = []
        for k in full_doc_numbers(text):
            r = self.by_key.get(k)
            if (
                r
                and k not in exclude
                and r.get("ngay_het_hieu_luc")
                and r["ngay_het_hieu_luc"] <= as_of.isoformat()
            ):
                s = self.successor(k, as_of)
                out.append(
                    {
                        "so_van_ban": r["so_van_ban"],
                        "het_tu": r["ngay_het_hieu_luc"],
                        "thay_boi": s["so_van_ban"] if s else r.get("bi_thay_the_boi", ""),
                        "co_trong_kho": bool(s and s.get("file")),
                    }
                )
        return out
