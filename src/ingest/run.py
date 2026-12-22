"""Nạp kho tri thức từ sổ nguồn: python -m src.ingest.run [--mode real] [--don-vi bv]"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path

from src.common.config import ROOT, kho_dir, load_config
from src.common.text_norm import n_words

from . import don_vi as dv
from . import kho_a, kho_b, nguon

META = (
    "so_van_ban",
    "ten_van_ban",
    "loai_van_ban",
    "co_quan_ban_hanh",
    "ngay_ky",
    "ngay_hieu_luc",
    "ngay_het_hieu_luc",
    "trang_thai_hieu_luc",
    "bi_thay_the_boi",
    "sua_doi_boi",
    "url_nguon",
    "da_kiem_tra",
    "phien_ban",
    "loai_van_ban",
)
BAN = "3"  # đổi số này khi sửa cách cắt đoạn, để bỏ kết quả nhớ tạm cũ


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def doc_mot(d: dict, cfg: dict) -> list[dict]:
    """Đọc một tài liệu thành các đoạn. Có nhớ tạm theo nội dung file, nên đổi ngày hiệu lực không phải đọc lại."""
    p, c, lc, cd, an = (
        ROOT / d["file"],
        cfg["chunking"],
        cfg["legal_chunking"],
        cfg["chunking_don_vi"],
        nguon.ds_an_ten(),
    )
    pdf = p.with_suffix(".pdf")
    khoa = hashlib.sha256(
        json.dumps(
            [
                BAN,
                _sha(p),
                _sha(pdf) if pdf.exists() else "",
                d["kho"],
                d["kieu_nap"],
                d["so_van_ban"],
                d["ten_van_ban"],
                d["phien_ban"],
                c,
                lc,
                cd,
                an,
            ],
            ensure_ascii=False,
        ).encode()
    ).hexdigest()[:24]
    f = kho_dir("cache") / f"{khoa}.json"
    if f.exists():
        got = json.loads(f.read_text(encoding="utf-8"))
    else:
        if d["kieu_nap"] == "hdsd":
            got = kho_a.parse_hdsd(
                p,
                d["ten_van_ban"],
                d["phien_ban"],
                c["max_words"],
                kho_a.page_map(pdf) if pdf.exists() else {},
            )
            if c["policy"] == "merge":
                got = kho_a.merge_small(got, c["min_words"], c["max_words"])
        elif p.suffix.lower() == ".xlsx":  # Excel: mỗi sheet một mục, kho A hay B đều vậy (ADR-0008)
            got = dv.parse_xlsx(p, d, (lc if d["kho"] == "B" else cd)["max_words"])
        elif d["kieu_nap"] == "bang_xml" and p.suffix.lower() == ".pdf":
            got = kho_b.parse_xml_table(p, d)
        elif d["kho"] == "B":
            got = kho_b.parse_legal(p, d, lc["max_words"], lc["min_words"], d["kieu_nap"] != "than_van")
        else:
            got = dv.parse(p, d, cd["max_words"], cd["min_words"])
        if not got:  # không nhận ra cấu trúc riêng thì đọc theo mục
            got = dv.parse(p, d, cd["max_words"], cd["min_words"])
        if an:
            for x in got:
                for k in ("title", "content", "citation_label"):
                    x[k] = nguon.an_ten(x[k], an)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(got, ensure_ascii=False), encoding="utf-8")
    for x in got:
        x["meta"] |= {k: d[k] for k in META} | {
            "nguon_id": d["id"],
            "kho_nguon": d["don_vi"],
            "trang_thai_hieu_luc": d["trang_thai_hieu_luc"] or ("con_hieu_luc" if d["ngay_hieu_luc"] else ""),
        }
    return got


def _mark_changed(chunks: list[dict]) -> None:
    """Trường XML đã bị quyết định sau sửa: ghi vào chunk để trợ lý cảnh báo, không sửa nguyên văn văn bản cũ."""
    p = ROOT / "docs/bo_tai_lieu/truong_xml.csv"
    if not p.exists():
        return
    new = {
        (r["bang"], r["truong"]): r["khac_voi_kho"]
        for r in csv.DictReader(p.open(encoding="utf-8-sig"))
        if r["khac_voi_kho"]
    }
    for c in chunks:
        m = c["meta"]
        if m["so_van_ban"] == "130/QĐ-BYT":
            m["da_doi"] = {f: new[m["phu_luc"], f] for f in m.get("chi_tieu", []) if (m["phu_luc"], f) in new}


def nap(cfg: dict, don_vi: str) -> dict:
    """Dựng kho của một đơn vị: tài liệu của đơn vị + tài liệu dùng chung + văn bản pháp quy. Chỉ lấy nguồn đã duyệt và có file."""
    dau = nguon.ma_so_nguon()
    ca, cb, files, loi = [], [], [], []
    for d in nguon.doc_so():
        if (
            d["su_dung"] != "co"
            or not d["file"]
            or (d["kho"] == "A" and d["don_vi"] not in (don_vi, "chung"))
        ):
            continue
        if not (ROOT / d["file"]).exists():
            loi.append({"id": d["id"], "so_van_ban": d["so_van_ban"], "loi": f"không thấy file {d['file']}"})
            continue
        try:
            got = doc_mot(d, cfg)
        except Exception as e:  # một file hỏng không được làm sập cả kho
            loi.append({"id": d["id"], "so_van_ban": d["so_van_ban"], "loi": str(e)[:200]})
            continue
        (ca if d["kho"] == "A" else cb).extend(got)
        files.append(
            {
                "id": d["id"],
                "kho": d["kho"],
                "so_van_ban": d["so_van_ban"],
                "file": d["file"],
                "chunks": len(got),
                "trang_thai": d["trang_thai_hieu_luc"],
                "da_kiem_tra": d["da_kiem_tra"],
            }
        )
    _mark_changed(cb)
    if not ca + cb:
        raise SystemExit("Không có nguồn nào đọc được. Mở trang /nguon để nhập và duyệt tài liệu.")
    out = kho_dir(don_vi)
    out.mkdir(parents=True, exist_ok=True)
    data = "\n".join(json.dumps(c, ensure_ascii=False) for c in ca + cb) + "\n"
    (out / "chunks.jsonl").write_text(data, encoding="utf-8")
    man = {
        "kb_version": f"A{don_vi}-B-{hashlib.sha256(data.encode()).hexdigest()[:10]}",
        "ngay_tao": date.today().isoformat(),
        "profile": don_vi,
        "ma_so_nguon": dau,
        "chunking": cfg["chunking"],
        "legal_chunking": cfg["legal_chunking"],
        "nguon": files,
        "loi": loi,
        "so_chunk": {"A": len(ca), "B": len(cb)},
    }
    (out / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    return man


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["demo", "real"])
    ap.add_argument("--don-vi", help="mặc định: mọi đơn vị có tài liệu riêng trong sổ")
    a = ap.parse_args()
    cfg = load_config(a.mode)
    co = {d["don_vi"] for d in nguon.doc_so() if d["kho"] == "A" and d["file"] and d["su_dung"] == "co"} - {
        "chung"
    }
    for u in [a.don_vi] if a.don_vi else sorted(co | {cfg["kb_profile"]}):
        if u not in cfg["don_vi"]:
            raise SystemExit(f"Đơn vị '{u}' chưa khai báo ở mục don_vi trong config.yaml")
        m = nap(cfg, u)
        chunks = [
            json.loads(x) for x in (kho_dir(u) / "chunks.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        w = sorted(n_words(c["content"]) for c in chunks if c["kho"] == "A") or [0]
        st = Counter(c["meta"]["trang_thai_hieu_luc"] for c in chunks if c["kho"] == "B")
        print(
            f"[{cfg['don_vi'][u]}] {m['kb_version']}: tài liệu đơn vị {m['so_chunk']['A']} đoạn (trung vị {w[len(w) // 2]} từ), văn bản pháp quy {m['so_chunk']['B']} đoạn {dict(st)}"
        )
        for x in m["loi"]:
            print(f"  ! {x['so_van_ban']}: {x['loi']}")
        if un := [f["so_van_ban"] for f in m["nguon"] if f["kho"] == "B" and not f["da_kiem_tra"]]:
            print(f"  ! {len(un)} văn bản pháp quy CHƯA có người kiểm tra hiệu lực")


if __name__ == "__main__":
    main()
