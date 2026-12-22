from datetime import date

import pytest

from src.common.text_norm import canon_doc_no
from src.eval.anchors import match
from src.retrieval.router import clinical, route
from src.retrieval.temporal import in_force

NOW = date(2026, 12, 22)


@pytest.mark.parametrize(
    "q,r",
    [
        ("Cách hủy phiếu thu", "A"),
        ("cach huy phieu thu", "A"),
        ("Kê đơn tối đa bao nhiêu ngày theo thông tư?", "B"),
        ("Phần mềm báo NB-01, quy định thế nào", "AB"),
        ("Trường MA_BENH_CHINH ghi gì", "AB"),
        ("trời hôm nay đẹp", "auto"),
    ],
)
def test_route(q, r):
    assert route(q)[0] == r


def test_clinical_refused_but_rule_questions_kept():
    assert clinical("Liều amoxicillin cho trẻ 12 kg là bao nhiêu?", "auto")
    q = "Quy định ghi liều dùng cho trẻ trên đơn thế nào theo thông tư"
    assert not clinical(q, route(q)[0])


def test_in_force_boundary():
    m = {
        "trang_thai_hieu_luc": "het_hieu_luc",
        "ngay_hieu_luc": "2018-03-01",
        "ngay_het_hieu_luc": "2025-07-01",
    }
    assert (
        in_force(m, date(2025, 6, 30))
        and not in_force(m, date(2025, 7, 1))
        and not in_force(m, date(2018, 2, 28))
    )
    assert not in_force({"trang_thai_hieu_luc": "het_hieu_luc", "ngay_hieu_luc": "2018-03-01"}, NOW)


def test_no_expired_chunk_ever(bot):
    from src.eval.offline import load

    for r in load("dev") + load("expired_trap"):
        for day in (NOW, date(2024, 6, 1)):
            s = bot.retriever.search(r["cau_hoi"], day)
            assert all(
                in_force(h.chunk["meta"], day) for k in s.ranked for h in s.ranked[k] if h.chunk["kho"] == "B"
            )


def test_as_of_switches_document(bot):
    def docs(day):
        s = bot.retriever.search("Kê đơn ngoại trú tối đa bao nhiêu ngày thuốc theo thông tư?", day)
        return {h.chunk["meta"]["so_van_ban"] for h in s.hits["B"]}

    assert "26/2025/TT-BYT" in docs(NOW) and "52/2017/TT-BYT" not in docs(NOW)
    assert "52/2017/TT-BYT" in docs(date(2024, 6, 1))


def test_expired_doc_without_successor_refused(bot):
    a = bot.ask("Mức hưởng BHYT không đúng tuyến theo Nghị định 146?", NOW)
    assert a["refused"] and any("188/2025/NĐ-CP" in w and "chưa có trong kho" in w for w in a["warnings"])


def test_linked_hop_picks_right_basis(bot):
    s = bot.retriever.search("Bảng kê báo BK-03 thì xử lý thế nào, căn cứ ở đâu?", NOW)
    assert match("QT-SIM-7.3", s.hits["A"][0].chunk) and any(
        match("130/QĐ-BYT|Bảng 1|GT_THE_DEN", h.chunk) for h in s.hits["B"]
    )


def test_stale_reference_warning(bot):
    c = next(
        c
        for c in bot.index.chunks
        if c["kho"] == "B" and c["meta"]["so_van_ban"] == "130/QĐ-BYT" and "56/2017/TT-BYT" in c["content"]
    )
    r = bot.registry.stale_refs(c["content"], NOW)
    assert any(
        canon_doc_no(x["so_van_ban"]) == canon_doc_no("56/2017/TT-BYT") and x["thay_boi"] == "25/2025/TT-BYT"
        for x in r
    )
