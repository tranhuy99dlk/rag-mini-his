from src.common.pii import scrub
from src.common.text_norm import best_section, canon_doc_no, doc_refs, full_doc_numbers


def test_doc_numbers():
    assert canon_doc_no("05/2016/TT-BYT") == canon_doc_no("5/2016/TT-BYT")
    assert ("qđ", "130") in [(k, n) for k, n, _ in doc_refs("theo QĐ 130 thì sao")]
    assert len(full_doc_numbers("Thông tư số 26/2025/TT-BYT và Nghị định 188/2025/NĐ-CP")) == 2


def test_pii_scrubbed():
    q, k = scrub(
        "Bệnh nhân Nguyễn Văn An sinh 12/3/1980 thẻ GD4444444444444 sđt 0905123456 CCCD 044080001234 không chốt được"
    )
    for x in ("Nguyễn Văn An", "12/3/1980", "4444444444", "0905123456", "044080001234"):
        assert x not in q
    assert {"ho_ten", "ngay_sinh", "the_bhyt"} <= set(k) and "không chốt được" in q


def test_pii_keeps_domain_text():
    for s in (
        "Bảng kê báo BK-03 theo 130/QĐ-BYT",
        "Kê đơn 30 ngày theo Thông tư 26/2025/TT-BYT",
        "Trường MA_BENH_CHINH ghi thế nào",
        "Ca BN-TEST-0002 báo lỗi",
    ):
        assert scrub(s) == (s, [])


def test_best_section_prefers_error_code():
    t = "QT-SIM-7.1. Lỗi BK-01: a\nCăn cứ: X\n\nQT-SIM-7.3. Lỗi BK-03: b\nCăn cứ: Y"
    assert "Căn cứ: Y" in best_section("BK-03 căn cứ nào", t)
