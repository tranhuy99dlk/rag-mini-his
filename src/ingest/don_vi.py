"""Đọc tài liệu bất kỳ của đơn vị (quy trình, quy chế, hướng dẫn): cắt theo mục, giữ số mục và số trang để trích dẫn.

Chỗ tài liệu để trống hoặc ghi "[xx]", "[02] ngày", "[Bệnh viện xác nhận]" được đổi thành "(chưa chốt)", để trợ lý trả lời là không biết.
"""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from pathlib import Path

from src.common.text_norm import clean, n_words

from . import ocr
from .blocks import read_blocks
from .ocr import KhongDocDuoc  # noqa: F401  (giữ tên dv.KhongDocDuoc cho nơi gọi)

CHUA_CHOT = "(chưa chốt)"
_DV = r"(?:phút|giờ|ngày|tuần|tháng|quý|năm|%|ký tự)"
CHO_TRONG = re.compile(
    rf"\[\s*(?:x{{2,}}|\.{{2,}}|…+|\d{{1,3}}\s*{_DV}[^\]]*|(?:hằng\s+)?(?:ngày|tháng|quý|giờ)(?:\s*[/,]\s*(?:ngày|tháng|quý|năm))*"
    rf"|[^\]]*(?:(?<!ký )xác nhận(?! đã)|bổ sung mã|cần bổ sung|dự thảo ghi)[^\]]*)\s*:?\s*\]|\[\s*\d{{1,3}}\s*\](?=\s*{_DV})",
    re.I,
)
_MUC = re.compile(
    r"^((?:PHỤ LỤC|Phụ lục|Điều|Chương|CHƯƠNG|Phần|PHẦN)\s+(?:số\s+)?[\dIVXLC]+|\d{1,2}(?:\.\d{1,2}){0,4})\s*[.:)]?\s+(.*)$"
)
_MUC_CON = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){1,4})\s*[.:)]?\s+(\S.*)$")
_FORM = re.compile(r"[.…_]{4,}|(?:☐.*){2,}")


def doc_khoi(path: Path) -> list[tuple]:
    """[(loại, cấp, chữ hoặc bảng, trang)]"""
    ext = path.suffix.lower()
    if ext == ".txt":
        return [
            ("p", 0, clean(x), None)
            for x in path.read_text(encoding="utf-8", errors="replace").splitlines()
            if x.strip()
        ]
    if ext == ".xlsx":
        return [
            k
            for ten, dong in doc_xlsx(path)
            for k in (("h", 1, ten, None), ("table", 0, [c for _, c in dong], None))
        ]
    if ext != ".pdf":
        return [(*b, None) for b in read_blocks(path)]
    trang = ocr.chu_pdf(path)
    if ocr.it_chu(trang):  # ảnh quét: nhận dạng chữ, trang mờ bị bỏ (YC-TL-02.9)
        trang = ocr.nhan_dang(path).trang
    lap = Counter(
        re.sub(r"\d+", "#", x) for t in trang for x in dict.fromkeys(t[:2] + t[-2:])
    )  # đầu trang, chân trang
    out = []
    for i, t in enumerate(trang, 1):
        out += [
            ("p", 0, x, i)
            for j, x in enumerate(t)
            if not (
                len(trang) > 3 and (j < 2 or j >= len(t) - 2) and lap[re.sub(r"\d+", "#", x)] > len(trang) / 2
            )
        ]
    return out


def dong_chu(path: Path) -> list[str]:
    """Toàn bộ chữ theo dòng, dùng để nhận biết số hiệu, ngày tháng."""
    out = []
    for k, _, v, _ in doc_khoi(path):
        out += (
            [x for r in v for c in r for x in c.split("\n") if x.strip()]
            if k == "table"
            else [x for x in v.split("\n") if x.strip()]
        )
    return out


def _dong_bang(rows: list[list[str]]) -> list[str]:
    out = []
    for r in rows:
        o = []
        for c in r:
            c = " ".join(
                dict.fromkeys(x.strip(" >-–•") for x in c.replace("↓", " ").split("\n") if x.strip(" >-–•↓"))
            )
            if c and c not in o:
                o.append(c)
        if o and not (len(o) == 1 and len(o[0]) < 3):
            out.append(" | ".join(o))
    return out


def tach_muc(khoi: list[tuple]) -> list[dict]:
    secs: list[dict] = [{"so": "", "ten": "", "dong": [], "trang": khoi[0][3] if khoi else None, "cha": ""}]
    cha: dict[int, str] = {}

    def mo(so: str, ten: str, cap: int, tr) -> None:
        for c in [c for c in cha if c >= cap]:
            del cha[c]
        secs.append(
            {"so": so, "ten": ten, "dong": [], "trang": tr, "cha": " > ".join(cha[c] for c in sorted(cha))}
        )
        if ten:
            cha[cap] = f"{so}. {ten}".strip(". ") if so else ten

    for k, cap, v, tr in khoi:
        if k == "table":
            secs[-1]["dong"] += _dong_bang(v)
            continue
        m = _MUC.match(v)
        if k == "h" or (m and re.match(r"(?i)phụ lục|điều|chương|phần", m[1]) and n_words(v) < 30):
            so, ten = (m[1], m[2]) if m else ("", v)
            mo(
                so if not so.isupper() or so[:1].isdigit() else so.capitalize().replace("lục", "lục"),
                ten,
                so.count(".") + 1 if so[:1].isdigit() else max(1, cap),
                tr,
            )
        elif m2 := _MUC_CON.match(v):
            ten, _, con = (
                m2[2].partition(". ")
                if ". " in m2[2][:90]
                else m2[2].partition(": ")
                if ": " in m2[2][:90]
                else ("", "", m2[2])
            )
            if n_words(m2[2]) <= 14 and not con:
                ten, con = m2[2], ""
            mo(m2[1], ten.strip(" :.") if n_words(ten) <= 14 else "", m2[1].count(".") + 1, tr)
            if con or n_words(ten) > 14:
                secs[-1]["dong"].append(con if n_words(ten) <= 14 else m2[2])
        elif re.match(r"^\d{1,2}\.\s+[^a-zà-ỹ]{6,}$", v):  # "6. NỘI DUNG THỰC HIỆN" trong PDF
            mo(m[1], m[2], 1, tr)
        elif not _FORM.search(v):
            secs[-1]["dong"].append(("- " if k == "li" else "") + v)
    danh_so = [s for s in secs if s["so"]]
    if len(danh_so) >= 3:  # có đánh số mục: bỏ bìa, nơi nhận, người soạn thảo
        secs = secs[secs.index(danh_so[0]) :]
    return [s for s in secs if s["dong"] and not re.search(r"(?i)^(mục lục|nơi nhận)", s["ten"])]


def _o(v) -> str:
    if v is None:
        return ""
    if hasattr(v, "strftime"):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return clean(str(v))


def doc_xlsx(path: Path) -> list[tuple[str, list[tuple[int, list[str]]]]]:
    """[(tên sheet, [(số dòng trong Excel, các ô)])]. Đọc giá trị đã tính, không đọc công thức."""
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        out = []
        for ws in wb.worksheets:
            dong = [
                (i, o)
                for i, r in enumerate(ws.iter_rows(values_only=True), start=1)
                if any(o := [_o(v) for v in r])
            ]
            if dong:
                out.append((clean(ws.title), dong))
        return out
    finally:
        wb.close()


def parse_xlsx(path: Path, doc: dict, max_words: int) -> list[dict]:
    """Mỗi sheet là một mục; dòng tiêu đề lặp lại ở mỗi đoạn; trích dẫn ghi tên sheet và số dòng (YC-TL-02.8)."""
    so_vb, out = doc["so_van_ban"], []
    for ten, dong in doc_xlsx(path):
        dau = next((c for _, c in dong if sum(bool(x) for x in c) >= 2), None)
        cot = [x or f"Cột {j + 1}" for j, x in enumerate(dau)] if dau else []
        than = [(i, c) for i, c in dong if c is not dau] if dau else dong
        nhom: list[list[tuple[int, str]]] = [[]]
        for i, c in than:
            ln = "; ".join(
                f"{cot[j] if j < len(cot) else f'Cột {j + 1}'}: {x}" if cot else x
                for j, x in enumerate(c)
                if x
            )
            ln = CHO_TRONG.sub(CHUA_CHOT, ln)
            if nhom[-1] and n_words(" ".join(x for _, x in nhom[-1])) + n_words(ln) > max_words - 60:
                nhom.append([])
            nhom[-1].append((i, ln))
        for g in (g for g in nhom if g):
            vt = f"Sheet {ten}, dòng {g[0][0]}" + (f"–{g[-1][0]}" if len(g) > 1 else "")
            chu = (
                f"{so_vb}. {doc['ten_van_ban']}\nSheet: {ten}\n"
                + (f"Các cột: {' | '.join(cot)}\n" if cot else "")
                + "\n".join(x for _, x in g)
            )
            out.append(
                {
                    "chunk_id": f"{doc['kho']}:" + hashlib.sha256(f"{so_vb}|{vt}".encode()).hexdigest()[:16],
                    "kho": doc["kho"],
                    "title": f"{so_vb} – {vt}. {doc['ten_van_ban']}",
                    "content": clean(chu),
                    "citation_label": f"[{so_vb} – {vt}]",
                    "meta": {
                        "ten_tai_lieu": doc["ten_van_ban"],
                        "phan_he": ten,
                        "phien_ban_tai_lieu": doc.get("phien_ban", ""),
                        "muc": vt,
                        "qt_codes": [f"{so_vb}|{ten}"],
                        "menu_path": "",
                        "trang": None,
                        "part": len(out),
                        "vai_tro_nguoi_dung": ["khac"],
                        "can_xac_nhan": False,
                        "dieu": "",
                        "khoan": [],
                        "phu_luc": vt if doc["kho"] == "B" else "",
                        "chuong": "",
                        "chunk_hieu_luc_tu": "",
                        "chunk_hieu_luc_den": "",
                        "don_vi": True,
                    },
                }
            )
    return out


def parse(path: Path, doc: dict, max_words: int, min_words: int) -> list[dict]:
    """Chunk theo mục; mục ngắn cùng phần thì gộp, mục dài thì cắt ở ranh giới dòng và lặp lại tên mục."""
    if path.suffix.lower() == ".xlsx":
        return parse_xlsx(path, doc, max_words)
    khoi = doc_khoi(path)
    if not khoi:
        raise KhongDocDuoc("file không có nội dung chữ")
    manh: list[dict] = []
    for s in tach_muc(khoi):
        ten = (
            f"Mục {s['so']}. {s['ten']}".strip()
            if s["so"][:1].isdigit()
            else f"{s['so']}. {s['ten']}".strip(". ") or "Nội dung"
        )
        dong = [CHO_TRONG.sub(CHUA_CHOT, x) for x in s["dong"]]
        cur: list[str] = []
        for x in dong + [None]:
            if x is None or (cur and n_words(" ".join(cur)) + n_words(x) > max_words - 60):
                manh.append(
                    {
                        "so": s["so"],
                        "ten": ten,
                        "trang": s["trang"],
                        "goc": s["so"].split(".")[0],
                        "cha": s["cha"],
                        "chu": CHO_TRONG.sub(CHUA_CHOT, ten) + "\n" + "\n".join(cur),
                    }
                )
                cur = []
            if x is not None:
                cur += (
                    [x] if n_words(x) <= max_words else [" ".join(w) for w in _bam(x.split(), max_words - 60)]
                )
    nhom: list[list[dict]] = []
    for p in manh:
        if (
            nhom
            and nhom[-1][0]["goc"] == p["goc"]
            and sum(n_words(x["chu"]) for x in nhom[-1]) < min_words
            and sum(n_words(x["chu"]) for x in nhom[-1]) + n_words(p["chu"]) <= max_words
        ):
            nhom[-1].append(p)
        else:
            nhom.append([p])
    out = []
    so_vb = doc["so_van_ban"]
    for i, g in enumerate(nhom):
        muc = list(dict.fromkeys(x["so"] for x in g if x["so"]))
        vt = (
            (("Mục " if muc[0][:1].isdigit() else "") + (muc[0] if len(muc) == 1 else f"{muc[0]}–{muc[-1]}"))
            if muc
            else f"Đoạn {i + 1}"
        )
        tr = sorted({x["trang"] for x in g if x["trang"]})
        nhan = (
            f"[{so_vb} – {vt}"
            + (f", tr. {tr[0]}" + (f"–{tr[-1]}" if len(tr) > 1 else "") if tr else "")
            + "]"
        )
        chu = (
            f"{so_vb}. {doc['ten_van_ban']}"
            + (f"\nPhần: {g[0]['cha']}" if g[0]["cha"] else "")
            + "\n"
            + "\n".join(x["chu"] for x in g)
        )
        out.append(
            {
                "chunk_id": f"{doc['kho']}:" + hashlib.sha256(f"{so_vb}|{vt}|{i}".encode()).hexdigest()[:16],
                "kho": doc["kho"],
                "title": f"{so_vb} – {vt}. {doc['ten_van_ban']}: "
                + "; ".join(dict.fromkeys(re.sub(r"^Mục [\d.]+ ?", "", x["ten"]) for x in g if x["ten"]))[
                    :200
                ],
                "content": clean(chu),
                "citation_label": nhan,
                "meta": {
                    "ten_tai_lieu": doc["ten_van_ban"],
                    "phan_he": g[0]["cha"],
                    "phien_ban_tai_lieu": doc.get("phien_ban", ""),
                    "muc": vt,
                    "qt_codes": [f"{so_vb}|{m}" for m in muc],
                    "menu_path": "",
                    "trang": tr[0] if tr else None,
                    "part": i,
                    "vai_tro_nguoi_dung": ["khac"],
                    "can_xac_nhan": False,
                    "dieu": "",
                    "khoan": [],
                    "phu_luc": vt if doc["kho"] == "B" else "",
                    "chuong": "",
                    "chunk_hieu_luc_tu": "",
                    "chunk_hieu_luc_den": "",
                    "don_vi": True,
                },
            }
        )
    return out


def _bam(w: list[str], n: int):
    for i in range(0, len(w), n):
        yield w[i : i + n]


def dem_chua_chot(path: Path) -> int:
    n = 0
    for k, _, v, _ in doc_khoi(path):
        n += (
            sum(len(CHO_TRONG.findall(c)) for r in v for c in r)
            if k == "table"
            else len(CHO_TRONG.findall(v))
        )
    return n
