"""Hai bộ tài liệu khớp với bảng dữ liệu, và trợ lý không trả lời theo bảng XML cũ mà không cảnh báo."""

import csv
import re

import pytest

from src.common.config import ROOT

D = ROOT / "docs/bo_tai_lieu"


def _csv(name):
    return list(csv.DictReader((D / name).open(encoding="utf-8-sig")))


def test_signing_table_matches_document():
    """Số chữ ký của từng phiếu trong Bộ 1 đúng bằng số bước trong quy_trinh_ky.csv; các bước đánh số liên tục."""
    t = (D / "BO_1_VAN_HANH_KY_SO_EMR.md").read_text(encoding="utf-8")
    phieu: dict[str, list[dict]] = {}
    for r in _csv("quy_trinh_ky.csv"):
        phieu.setdefault(r["ma_phieu"], []).append(r)
    for ma, buoc in phieu.items():
        assert [int(b["buoc"]) for b in buoc] == list(range(1, len(buoc) + 1)), ma
        dong = next(ln for ln in t.splitlines() if ln.startswith(f"| {ma} "))
        so = dong.split("|")[3].strip()
        assert so == str(len(buoc)) and buoc[0]["trang_thai"] == "ro", ma


def test_xml_table_matches_document():
    t = (D / "BO_2_KIEM_TRA_HO_SO_XML.md").read_text(encoding="utf-8")
    rows = _csv("truong_xml.csv")
    assert {b: sum(r["bang"] == b for r in rows) for b in ("Bảng 1", "Bảng 2", "Bảng 3", "Bảng 4")} == {
        "Bảng 1": 68,
        "Bảng 2": 39,
        "Bảng 3": 47,
        "Bảng 4": 12,
    }
    for r in rows:
        dai = "không giới hạn" if r["do_dai"] == "n" else r["do_dai"]
        assert f"| {r['truong']} | {r['stt']} | {r['kieu']}, {dai} |" in t, r


def test_all_references_between_sets_exist():
    t = "\n".join(p.read_text(encoding="utf-8") for p in D.glob("*.md"))
    assert set(re.findall(r"QT-K[ST]-\d+\.\d+", t)) == set(re.findall(r"^### (QT-K[ST]-\d+\.\d+)\.", t, re.M))


def test_changed_xml_field_never_answered_silently(bot):
    """Đoạn trích lấy từ bảng cũ thì phải cảnh báo trường đã đổi."""
    for f, q in (
        ("MA_LOAI_KCB", "MA_LOAI_KCB ghi mã loại hình khám chữa bệnh thế nào?"),
        ("MUC_HUONG", "Trường MUC_HUONG ghi mức hưởng BHYT thế nào?"),
        ("GIA_TRI", "Bảng 4 GIA_TRI ghi giá trị chỉ số xét nghiệm ra sao?"),
        ("MA_NGHE_NGHIEP", "130/QĐ-BYT quy định MA_NGHE_NGHIEP thế nào?"),
    ):
        r = bot.ask(q)
        assert any(c["kho"] == "B" for c in r["citations"]), q
        assert any(f in w and "đã đổi" in w for w in r["warnings"]), q


def test_named_document_missing_from_store(bot):
    if (bot.registry.get("3556/QĐ-BYT") or {}).get("file"):
        pytest.skip("đã nhập QĐ 3556")
    r = bot.ask("Theo QĐ 3556/QĐ-BYT trường MA_TTDV ghi gì?")
    assert any("chưa có bản gốc 3556/QĐ-BYT" in w for w in r["warnings"])
    assert not any("3556/QĐ-BYT đã hết hiệu lực" in w for w in r["warnings"])
    assert not [c for c in r["citations"] if c["kho"] == "B"]
