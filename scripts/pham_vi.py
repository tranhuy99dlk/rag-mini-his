"""So phạm vi hiện tại với lần chốt trước và chỉ ra chỗ bị ảnh hưởng. Chỉ báo, không sửa tài liệu hay mã nguồn.

make pham-vi                      xem thay đổi
make pham-vi-chot LY_DO="..."     ghi lại phạm vi hiện tại làm mốc, thêm một dòng vào nhật ký
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HS = ROOT / "ho-so"
MOC = HS / ".moc.json"
CN = re.compile(r"\bCN-[A-Z]{2}-\d{2}\b")
TRANG_THAI = ("làm", "để sau", "bỏ")


def doc_bang(text: str) -> dict[str, dict]:
    """Bảng chức năng trong 01_PHAM_VI.md → {mã: dòng}."""
    out: dict[str, dict] = {}
    for ln in text.splitlines():
        o = [x.strip() for x in ln.strip().strip("|").split("|")]
        if ln.startswith("| CN-") and len(o) == 7:
            if o[0] in out:
                raise SystemExit(f"01_PHAM_VI.md: mã {o[0]} bị lặp")
            out[o[0]] = dict(
                zip(("ma", "phan_he", "ten", "trang_thai", "dot", "man_hinh", "hdsd"), o, strict=True)
            )
    return out


def nguon() -> dict[str, str]:
    d = HS / "nguon"
    return {
        str(p.relative_to(d)): hashlib.sha256(p.read_bytes()).hexdigest()[:12]
        for p in sorted(d.rglob("*"))
        if p.is_file() and p.name not in ("README.md", ".DS_Store")
    }


def kiem_tra(cn: dict[str, dict], root: Path = ROOT) -> list[str]:
    """Tài liệu có khớp với bảng phạm vi không."""
    from minihis.web import SCREENS

    hs, loi = root / "ho-so", []
    yc, tc = ((hs / f).read_text(encoding="utf-8") for f in ("02_YEU_CAU.md", "05_TESTCASE.md"))
    hdsd = (root / "docs/hdsd_sim/HDSD_Mini-HIS.md").read_text(encoding="utf-8")
    test_py = "\n".join(p.read_text(encoding="utf-8") for p in (root / "tests").glob("*.py"))
    for ma, r in cn.items():
        if r["trang_thai"] not in TRANG_THAI:
            loi.append(
                f"{ma}: trạng thái '{r['trang_thai']}' không hợp lệ, chỉ dùng: {', '.join(TRANG_THAI)}"
            )
        if r["trang_thai"] != "làm":
            continue
        k = ma[3:]
        if f"### {ma}" not in yc or f"YC-{k}." not in yc:
            loi.append(f"{ma}: chưa có yêu cầu trong 02_YEU_CAU.md")
        if f"TC-{k}." not in tc:
            loi.append(f"{ma}: chưa có testcase trong 05_TESTCASE.md")
        if r["dot"] == "0" and r["man_hinh"].startswith("SIM-") and r["man_hinh"] not in SCREENS:
            loi.append(f"{ma}: ghi là đã có nhưng phần mềm không có màn hình {r['man_hinh']}")
        if r["dot"] != "0" and r["man_hinh"] in SCREENS:
            loi.append(f"{ma}: màn hình {r['man_hinh']} đã có trong phần mềm, đổi Đợt thành 0")
        if r["hdsd"] != "-":
            for q in re.findall(r"\d+\.\d+", r["hdsd"]):
                if f"### QT-SIM-{q}." not in hdsd:
                    loi.append(f"{ma}: HDSD không có quy trình QT-SIM-{q}")
        elif r["dot"] == "0" and r["man_hinh"].startswith("SIM-"):
            loi.append(f"{ma}: đã có màn hình nhưng chưa ghi quy trình HDSD")
    for p in sorted(hs.glob("*.md")):
        if p.name != "07_NHAT_KY.md":
            for m in sorted(set(CN.findall(p.read_text(encoding="utf-8"))) - set(cn)):
                loi.append(f"{p.name}: nhắc tới {m} nhưng bảng phạm vi không có mã này")
    for t in sorted(set(re.findall(r"\| (test_\w+) \|", tc))):
        if f"def {t}(" not in test_py:
            loi.append(f"05_TESTCASE.md: ghi kiểm thử {t} nhưng tests/ không có")
    return loi


def thay_doi(cu: dict[str, dict], moi: dict[str, dict]) -> dict[str, str]:
    out = {}
    for ma in sorted(cu.keys() | moi.keys()):
        a, b = cu.get(ma), moi.get(ma)
        if a is None:
            out[ma] = f"thêm mới: {b['ten']} ({b['trang_thai']})"
        elif b is None:
            out[ma] = f"xóa khỏi bảng: {a['ten']}"
        elif d := [f"{k}: {a[k]} → {b[k]}" for k in a if a[k] != b[k]]:
            out[ma] = f"{b['ten']}: " + "; ".join(d)
    return out


def anh_huong(ma: str, rows: list[dict]) -> list[str]:
    """Các chỗ nhắc tới chức năng: mã chức năng, yêu cầu, testcase, màn hình, quy trình HDSD."""
    khoa = {ma}
    for r in rows:
        khoa |= {r["man_hinh"]} if r["man_hinh"] not in ("-", "") else set()
        khoa |= {f"QT-SIM-{q}" for q in re.findall(r"\d+\.\d+", r["hdsd"])}
    khoa |= {f"YC-{ma[3:]}", f"TC-{ma[3:]}"}
    rx = re.compile("|".join(rf"{re.escape(k)}(?![\d])" for k in sorted(khoa)))
    out = []
    for d, pats in (
        ("ho-so", ["*.md"]),
        ("docs/hdsd_sim", ["*.md"]),
        ("docs/bo_tai_lieu", ["*.md", "*.csv"]),
        ("minihis", ["*.py", "*.html", "*.yaml"]),
        ("tests", ["*.py"]),
        ("data/benchmark", ["*.jsonl"]),
    ):
        for pat in pats:
            for p in sorted((ROOT / d).rglob(pat)):
                if p.name in ("01_PHAM_VI.md", "07_NHAT_KY.md"):
                    continue
                n = [i for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if rx.search(ln)]
                if n:
                    out.append(
                        f"{p.relative_to(ROOT)}: dòng {', '.join(map(str, n[:8]))}{' …' if len(n) > 8 else ''}"
                    )
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chot", metavar="LY_DO")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT))
    cn, ng = doc_bang((HS / "01_PHAM_VI.md").read_text(encoding="utf-8")), nguon()
    moc = json.loads(MOC.read_text(encoding="utf-8")) if MOC.exists() else {"chuc_nang": {}, "nguon": {}}
    dem = {t: sum(r["trang_thai"] == t for r in cn.values()) for t in TRANG_THAI}
    co = sum(r["trang_thai"] == "làm" and r["dot"] == "0" for r in cn.values())
    print(
        f"Phạm vi: {dem['làm']} chức năng làm ({co} đã có mã nguồn), {dem['để sau']} để sau, {dem['bỏ']} bỏ."
    )

    td = thay_doi(moc["chuc_nang"], cn) if MOC.exists() else {}
    for ma, s in td.items():
        print(f"\n● {ma} {s}")
        for x in anh_huong(ma, [r for r in (moc["chuc_nang"].get(ma), cn.get(ma)) if r]) or [
            "chưa có file nào nhắc tới"
        ]:
            print(f"    xem lại {x}")
    tl = [
        f"{'tài liệu mới' if f not in moc['nguon'] else 'tài liệu đã sửa'}: {f}"
        for f, h in ng.items()
        if moc["nguon"].get(f) != h
    ]
    tl += [f"tài liệu đã bỏ: {f}" for f in moc["nguon"] if f not in ng]
    if tl:
        print("\nTài liệu trong ho-so/nguon thay đổi, cần xem có làm đổi phạm vi không:")
        print("\n".join(f"  {x}" for x in tl))
    if not td and not tl:
        print("Không có thay đổi so với lần chốt trước." if MOC.exists() else "Chưa chốt lần nào.")

    loi = kiem_tra(cn)
    if loi:
        print(f"\nCòn {len(loi)} chỗ chưa khớp:")
        print("\n".join(f"  - {x}" for x in loi))
    if a.chot is None:
        return 0
    if not a.chot.strip():
        print('\nChưa chốt: cần lý do. Ví dụ: make pham-vi-chot LY_DO="bỏ phần dược"')
        return 1
    if loi:
        print("\nChưa chốt: sửa các chỗ chưa khớp trước.")
        return 1
    MOC.write_text(
        json.dumps(
            {"ngay": date.today().isoformat(), "chuc_nang": cn, "nguon": ng}, ensure_ascii=False, indent=1
        ),
        encoding="utf-8",
    )
    nd = (
        "; ".join([f"{m} {s}" for m, s in td.items()] + tl)
        or f"Mốc phạm vi: {dem['làm']} làm, {dem['để sau']} để sau, {dem['bỏ']} bỏ"
    )
    p, sep = HS / "07_NHAT_KY.md", "|---|---|---|\n"
    p.write_text(
        p.read_text(encoding="utf-8").replace(
            sep,
            f"{sep}| {date.today():%d/%m/%Y} | {nd.replace('|', '/')} | {a.chot.strip().replace('|', '/')} |\n",
            1,
        ),
        encoding="utf-8",
    )
    print("\nĐã chốt phạm vi và ghi nhật ký.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
