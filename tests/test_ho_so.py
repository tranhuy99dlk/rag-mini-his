"""Kho hồ sơ khớp với phần mềm, và lệnh kiểm tra phạm vi bắt được thay đổi."""

import csv
import importlib.util
import re

from minihis.rules import RULES
from src.common.config import ROOT, load_config

spec = importlib.util.spec_from_file_location("pham_vi", ROOT / "scripts/pham_vi.py")
pv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pv)
CN = pv.doc_bang((ROOT / "ho-so/01_PHAM_VI.md").read_text(encoding="utf-8"))


def test_documents_match_scope():
    assert pv.kiem_tra(CN) == []


def test_every_screen_in_scope_table():
    from minihis.web import SCREENS

    assert set(SCREENS) == {
        r["man_hinh"] for r in CN.values() if r["dot"] == "0" and r["man_hinh"].startswith("SIM-")
    }


def test_change_detected_with_impact():
    moi = {k: dict(v) for k, v in CN.items()}
    moi["CN-KB-05"]["trang_thai"] = "bỏ"
    moi["CN-ZZ-01"] = moi["CN-KB-05"] | {
        "ma": "CN-ZZ-01",
        "trang_thai": "làm",
        "dot": "1",
        "man_hinh": "SIM-ZZ-01",
    }
    td = pv.thay_doi(CN, moi)
    assert set(td) == {"CN-KB-05", "CN-ZZ-01"} and "làm → bỏ" in td["CN-KB-05"]
    hit = "\n".join(pv.anh_huong("CN-KB-05", [CN["CN-KB-05"]]))
    for f in ("02_YEU_CAU.md", "05_TESTCASE.md", "HDSD_Mini-HIS.md", "minihis/web.py"):
        assert f in hit
    assert any("CN-ZZ-01: chưa có yêu cầu" in x for x in pv.kiem_tra(moi))


def test_new_rule_codes_do_not_clash():
    yc = (ROOT / "ho-so/02_YEU_CAU.md").read_text(encoding="utf-8")
    moi = re.findall(r"^\| ((?:KQ|KY|XM|HB|KH)-\d\d) \|", yc, re.M)
    assert len(moi) == len(set(moi)) and not set(moi) & {r["code"] for r in RULES}


def test_xml_mapping_matches_field_table():
    """Số chỉ tiêu trong 04_DU_LIEU.md phải đúng với bảng trường XML theo QĐ 3556."""
    t = (ROOT / "ho-so/04_DU_LIEU.md").read_text(encoding="utf-8")
    kb = {
        (r["bang"], r["truong"]): r
        for r in csv.DictReader((ROOT / "docs/bo_tai_lieu/truong_xml.csv").open(encoding="utf-8-sig"))
    }
    n = 0
    for b, body in re.findall(r"### (Bảng \d), .*?\n(.*?)(?=\n### |\Z)", t, re.S):
        for f, so in re.findall(r"\b([A-Z][A-Z_]+) \((\d+)\)", body):
            assert kb[b, f]["stt"] == so and kb[b, f]["mini_his"] == "co", (b, f, so)
            n += 1
    assert n > 50


def test_config_modes():
    a, b = load_config("demo"), load_config("real")
    assert a["generation"]["provider"] == "extractive" and b["generation"]["model"] == "qwen3.5:9b"
    assert a["retrieval"]["temporal_filter"]["enabled"] and b["retrieval"]["temporal_filter"]["enabled"]
    assert not load_config("demo", retrieval={"rerank": {"enabled": False}})["retrieval"]["rerank"]["enabled"]
