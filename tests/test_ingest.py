import re
from collections import Counter

from minihis.rules import RULES
from src.common.config import ROOT
from src.common.text_norm import n_words, nfc
from src.eval.anchors import match
from src.eval.offline import load


def test_chunk_schema(chunks):
    assert max(Counter(c["chunk_id"] for c in chunks).values()) == 1
    for c in chunks:
        assert c["kho"] in "AB" and c["citation_label"].startswith("[") and c["content"].strip()
        m = c["meta"]
        if c["kho"] == "B":
            assert m["so_van_ban"] and m["ngay_hieu_luc"] and m["trang_thai_hieu_luc"]
            assert m["dieu"] or m["phu_luc"], c["citation_label"]
        else:
            assert (
                m["trang"]
                and (m["menu_path"] or not m["muc"].startswith("QT-SIM"))
                and m["phien_ban_tai_lieu"]
                and m["ten_tai_lieu"]
            )


def test_kho_a_chunk_size(chunks, cfg):
    w = [n_words(c["content"]) for c in chunks if c["kho"] == "A"]
    assert max(w) <= cfg["chunking"]["max_words"] * 1.1
    assert sorted(w)[len(w) // 2] >= cfg["chunking"]["min_words"]


def test_kho_c_never_indexed(chunks):
    idx = nfc("\n".join(c["content"] for c in chunks))
    for n in ("dev", "ood", "expired_trap"):
        assert not [r["id"] for r in load(n) if nfc(r["cau_hoi"]) in idx]
    assert "benchmark" not in (ROOT / "src/ingest/run.py").read_text(encoding="utf-8")


def test_gold_and_rule_anchors_exist(chunks):
    anchors = {a for r in load("dev") for a in r["gold_a"] + r["gold_b"]} | {
        r["source_anchor"] for r in RULES if r["source_anchor"]
    }
    assert not [a for a in anchors if not any(match(a, c) for c in chunks)]


def test_every_rule_documented():
    t = (ROOT / "docs/hdsd_sim/HDSD_Mini-HIS.md").read_text(encoding="utf-8")
    for r in RULES:
        assert f"Lỗi {r['code']}:" in t
        if r["source_anchor"]:
            assert f"**Căn cứ:** {r['source_ref']}" in t


def test_hdsd_labels_match_screens():
    """Mọi nhãn in đậm trong bước thao tác phải có thật trên giao diện Mini-HIS."""
    ui = nfc(
        " ".join(
            p.read_text(encoding="utf-8")
            for p in (ROOT / "minihis").rglob("*")
            if p.suffix in (".html", ".py")
        )
    )
    t = nfc((ROOT / "docs/hdsd_sim/HDSD_Mini-HIS.md").read_text(encoding="utf-8"))
    steps = [ln for ln in t.splitlines() if re.match(r"\d+\. ", ln)]
    miss = {b for ln in steps for b in re.findall(r"\*\*(.+?)\*\*", ln) if b.lower() not in ui.lower()}
    assert not miss
