"""Sổ nguồn tài liệu: một file CSV cho mọi tài liệu trợ lý được đọc, quản lý trên trang /nguon hoặc mở bằng Excel.

Tài liệu chỉ được dùng khi: đã duyệt (su_dung = co), có file, và đang có hiệu lực tại ngày hỏi.
"""

from __future__ import annotations

import csv
import hashlib
import os
import re
from datetime import date
from pathlib import Path

from src.common.config import ROOT
from src.common.text_norm import DOC_NO, canon_doc_no, clean, strip_accents

SO = ROOT / "data/registry/nguon.csv"  # sổ nguồn
KHO = ROOT / "data/nguon"  # file nhập từ trang web, không commit
AN_TEN = KHO / "an_ten.txt"  # tên cần ẩn, không commit

COT = [
    "id",
    "kho",
    "don_vi",
    "so_van_ban",
    "ten_van_ban",
    "loai_van_ban",
    "co_quan_ban_hanh",
    "phien_ban",
    "ngay_ky",
    "ngay_hieu_luc",
    "ngay_het_hieu_luc",
    "trang_thai_hieu_luc",
    "thay_the_cho",
    "bi_thay_the_boi",
    "sua_doi_cho",
    "sua_doi_boi",
    "file",
    "kieu_nap",
    "su_dung",
    "sha256",
    "ten_goc",
    "ngay_nhap",
    "can_cu_hieu_luc",
    "url_nguon",
    "nguoi_kiem_tra",
    "ngay_kiem_tra",
    "ghi_chu",
]
NGAY = ("ngay_ky", "ngay_hieu_luc", "ngay_het_hieu_luc", "ngay_kiem_tra", "ngay_nhap")
TRANG_THAI = {"", "con_hieu_luc", "het_hieu_luc", "het_hieu_luc_mot_phan", "chua_hieu_luc"}
SU_DUNG = {"co", "cho_duyet", "khong"}
KIEU = {"", "than_van", "bang_xml", "hdsd", "don_vi"}
DUOI = {".docx", ".pdf", ".xlsx", ".md", ".txt"}
SAP_HET = 30  # ngày


class LoiSo(ValueError):
    pass


def tach(s: str) -> list[str]:
    return [x.strip() for x in re.split(r"[;\n]", s or "") if x.strip()]


# ------------------------------------------------------------------ đọc, ghi sổ
def kiem(r: dict, dong: str = "") -> None:
    """Sai định dạng thì báo ngay, không đoán."""
    ten = f"{dong}{r.get('so_van_ban') or r.get('ten_van_ban') or '?'}: "
    if not r.get("so_van_ban"):
        raise LoiSo(ten + "thiếu số hiệu hoặc mã tài liệu")
    if r["kho"] not in ("A", "B"):
        raise LoiSo(ten + "kho phải là A (tài liệu đơn vị) hoặc B (văn bản pháp quy)")
    if r["trang_thai_hieu_luc"] not in TRANG_THAI or r["su_dung"] not in SU_DUNG or r["kieu_nap"] not in KIEU:
        raise LoiSo(ten + "trạng thái, cách dùng hoặc kiểu nạp không hợp lệ")
    for k in NGAY:
        if r.get(k):
            try:
                date.fromisoformat(r[k])
            except ValueError as e:
                raise LoiSo(f"{ten}{k} phải dạng YYYY-MM-DD, đang là {r[k]!r}") from e
    a, b = r["ngay_hieu_luc"], r["ngay_het_hieu_luc"]
    if a and b and b <= a:
        raise LoiSo(ten + "ngày hết hiệu lực phải sau ngày hiệu lực")
    if r["trang_thai_hieu_luc"] == "het_hieu_luc" and not b:
        raise LoiSo(ten + "ghi hết hiệu lực thì phải có ngày hết hiệu lực")
    if r["su_dung"] == "co" and r["file"] and not a and r["loai_van_ban"] != "HDSD":
        raise LoiSo(ten + "phải có ngày hiệu lực thì mới dùng được")
    if canon_doc_no(r["so_van_ban"]) in {
        canon_doc_no(x) for x in tach(r["thay_the_cho"]) + tach(r["sua_doi_cho"])
    }:
        raise LoiSo(ten + "không thể thay thế hoặc sửa đổi chính nó")


def doc_tho(path: Path | None = None) -> list[dict]:
    """Các dòng đúng như trong file, chưa suy ra quan hệ."""
    with (path or SO).open(encoding="utf-8-sig", newline="") as f:
        return [{k: (r.get(k) or "").strip() for k in COT} for r in csv.DictReader(f)]


def ghi(rows: list[dict], path: Path | None = None) -> None:
    p = path or SO
    tmp = p.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, p)


def doc_so(path: Path | None = None) -> list[dict]:
    """Đọc, kiểm tra, rồi suy ra quan hệ: văn bản mới đã duyệt làm văn bản cũ hết hiệu lực. Quan hệ không ghi ngược vào file,
    nên bỏ dòng "thay thế cho" thì văn bản cũ trở lại như trước."""
    rows = doc_tho(path)
    for i, r in enumerate(rows, 2):
        kiem(r, f"Dòng {i}, ")
        r["key"] = canon_doc_no(r["so_van_ban"])
        r["da_kiem_tra"] = bool(r["nguoi_kiem_tra"] and r["ngay_kiem_tra"])
    by: dict[str, dict] = {}
    for r in rows:
        if r["key"] in by:
            raise LoiSo(f"Trùng số hiệu trong sổ: {r['so_van_ban']}")
        by[r["key"]] = r
    for moi in list(rows):
        if moi["su_dung"] != "co" or not moi["ngay_hieu_luc"]:
            continue
        for so in tach(moi["thay_the_cho"]):
            k = canon_doc_no(so)
            if k not in by:  # văn bản cũ chưa có trong sổ: thêm dòng tạm để trợ lý biết nó đã bị thay
                by[k] = dict.fromkeys(COT, "") | {
                    "kho": moi["kho"],
                    "don_vi": moi["don_vi"],
                    "so_van_ban": so,
                    "su_dung": "co",
                    "key": k,
                    "da_kiem_tra": False,
                    "ghi_chu": "Suy ra từ văn bản thay thế",
                }
                rows.append(by[k])
            cu = by[k]
            cu["bi_thay_the_boi"] = cu["bi_thay_the_boi"] or moi["so_van_ban"]
            cu["ngay_het_hieu_luc"] = min(filter(None, [cu["ngay_het_hieu_luc"], moi["ngay_hieu_luc"]]))
            cu["trang_thai_hieu_luc"] = "het_hieu_luc"
        for so in tach(moi["sua_doi_cho"]):
            if (cu := by.get(canon_doc_no(so))) and moi["so_van_ban"] not in tach(cu["sua_doi_boi"]):
                cu["sua_doi_boi"] = "; ".join(tach(cu["sua_doi_boi"]) + [moi["so_van_ban"]])
    return rows


def tinh_trang(r: dict, ngay: date) -> tuple[str, int | None]:
    """(tình trạng tại ngày đang xem, số ngày còn lại)."""
    iso = ngay.isoformat()
    con = (date.fromisoformat(r["ngay_het_hieu_luc"]) - ngay).days if r["ngay_het_hieu_luc"] else None
    if r["su_dung"] == "cho_duyet":
        return "cho_duyet", con
    if con is not None and con <= 0:
        return "het_hieu_luc", con
    if not r["file"]:
        return "chua_co_file", con
    if r["su_dung"] == "khong":
        return "ngung", con
    if not r["ngay_hieu_luc"]:
        return ("dang_hieu_luc" if r["loai_van_ban"] == "HDSD" else "thieu_ngay"), con
    if r["ngay_hieu_luc"] > iso:
        return "chua_hieu_luc", con
    return ("sap_het_han" if con is not None and con <= SAP_HET else "dang_hieu_luc"), con


def ma_so_nguon() -> str:
    """Dấu vết của sổ và danh sách ẩn tên; khác với lần nạp trước nghĩa là có thay đổi chưa áp dụng."""
    return hashlib.sha256(b"|".join(p.read_bytes() for p in (SO, AN_TEN) if p.exists())).hexdigest()[:16]


# ------------------------------------------------------------------ ẩn tên
def ds_an_ten() -> list[tuple[str, str]]:
    if not AN_TEN.exists():
        return []
    out = []
    for ln in AN_TEN.read_text(encoding="utf-8").splitlines():
        a, _, b = ln.partition("=>")
        if len(a.strip()) >= 3:
            out.append((a.strip(), b.strip() or "Bệnh viện"))
    return sorted(out, key=lambda x: -len(x[0]))


def an_ten(s: str, ds: list[tuple[str, str]]) -> str:
    for a, b in ds:
        rx = r"[\s\-–_]*".join(re.escape(w) for w in re.split(r"[\s\-–_]+", clean(a)) if w)
        s = re.sub(rf"(?<!\w){rx}(?!\w)", lambda _, b=b: b, s, flags=re.I)
    return s


# ------------------------------------------------------------------ nhận biết thông tin trong file
_NG = r"(?:ngày\s+)?(\d{1,2})\s*(?:tháng|/|-)\s*(\d{1,2})\s*(?:năm|/|-)\s*(\d{4})"
_NAY = r"(?:thông tư|nghị định|quyết định|luật|nghị quyết|quy trình|quy chế|quy định|hướng dẫn|tài liệu|văn bản) này"
_LOAI = (
    "Thông tư liên tịch",
    "Thông tư",
    "Nghị định",
    "Quyết định",
    "Nghị quyết",
    "Chỉ thị",
    "Công văn",
    "Luật",
    "Quy trình",
    "Quy chế",
    "Hướng dẫn",
    "Kế hoạch",
)
_CQ = (
    ("QH", "Quốc hội"),
    ("NĐ-CP", "Chính phủ"),
    ("BYT", "Bộ Y tế"),
    ("BTC", "Bộ Tài chính"),
    ("BHXH", "BHXH Việt Nam"),
    ("TTg", "Thủ tướng Chính phủ"),
    ("BNV", "Bộ Nội vụ"),
)


def _iso(m: re.Match | None) -> str:
    try:
        return date(int(m[3]), int(m[2]), int(m[1])).isoformat() if m else ""
    except ValueError:
        return ""


def doan_thong_tin(ten_file: str, dong: list[str]) -> dict:
    """Đề xuất thông tin từ nội dung file. Chỉ là gợi ý: người quản lý phải xem lại rồi mới duyệt."""
    stem = clean(Path(ten_file).stem)
    dau, het = "\n".join(dong[:90]), "\n".join(dong)
    r: dict[str, str] = {}
    luu_y: list[str] = []
    m = re.search(r"Số\s*:?\s*(" + DOC_NO.pattern[2:-2] + ")", dau)
    so = m[1] if m else ""
    if not so and (m := re.match(r"(\d{1,5})[_\- ](\d{4})?[_\- ]?((?:TT|QĐ|QD|NĐ|ND)[-_][A-ZĐ]{2,6})", stem)):
        so = (
            f"{m[1]}/"
            + (f"{m[2]}/" if m[2] else "")
            + m[3].replace("_", "-").replace("QD", "QĐ").replace("ND", "NĐ")
        )
    noi_bo = re.search(r"Mã (?:số|hiệu|tài liệu)(?: tài liệu)?\s*:\s*([A-ZĐ]{2,}[.\-][\w.\-/ ]{1,30})", dau)
    if noi_bo:
        r |= {"kho": "A", "kieu_nap": "don_vi", "so_van_ban": re.sub(r"\s+", "", noi_bo[1].split("\n")[0])}
    elif so and re.search(r"-(?:BYT|CP|BTC|BHXH|TTg|BNV|BCA)\b|QH\d", so):
        r |= {"kho": "B", "kieu_nap": "", "so_van_ban": so}
    else:
        r |= {"kho": "A", "kieu_nap": "don_vi", "so_van_ban": so or stem[:60]}
    if sum(bool(re.match(r"(?:\d+(?:\.\d+)*\.?\s+)?QT-(?:[A-Z]+-)?\d+\.\d+", x)) for x in dong) >= 3:
        r |= {"kieu_nap": "hdsd", "loai_van_ban": "HDSD"}
    elif r["kho"] == "B" and "MA_LK" in het and re.search(r"Kích thước\s+tối đa", het):
        r["kieu_nap"] = "bang_xml"
        luu_y.append("Có bảng trường XML; xem thử nội dung trước khi duyệt vì bảng có thể đọc lệch cột")
    if "loai_van_ban" not in r:
        cap = [x for x in dong[:60] if x.isupper()]
        r["loai_van_ban"] = next(
            (lo for lo in _LOAI for x in cap if x.lower().startswith(lo.lower())),
            "Quy trình" if noi_bo else "Tài liệu",
        )
    r["co_quan_ban_hanh"] = next((n for k, n in _CQ if k in r["so_van_ban"]), "") if r["kho"] == "B" else ""
    r["ten_van_ban"] = _ten(stem, dong, r)
    if m := re.search(r"(?:Lần ban hành|Phiên bản|Version)\s*:?\s*v?([\d.]+)", dau, re.I):
        r["phien_ban"] = m[1].strip(".")
    # ngày
    r["ngay_ky"] = _iso(re.search(r"(?:Ngày ban hành\s*:?\s*|,\s*ngày\s+)" + _NG, dau))
    if not r["ngay_ky"] and re.search(r"Ngày ban hành\s*:?\s*[.…_/\s]*[/.…]", dau):
        luu_y.append("Tài liệu chưa ghi ngày ban hành, có thể là bản dự thảo")
    # chỉ nhận câu nói về CHÍNH văn bản này; câu "Luật X có hiệu lực từ…" trong phần căn cứ là của văn bản khác
    hl = [x for x in dong if re.search(_NAY + r".{0,60}hiệu lực", x, re.I)]
    for x in hl:
        if m := re.search(r"hiệu lực(?: thi hành)?\s*(?:kể\s*)?từ\s+(?:ngày\s+)?" + _NG, x, re.I):
            r["ngay_hieu_luc"] = _iso(m)
            r["can_cu_hieu_luc"] = x[:180]
            break
        if re.search(r"hiệu lực(?: thi hành)?\s*(?:kể\s*)?từ ngày (?:ký|ban hành)", x, re.I) and r["ngay_ky"]:
            r["ngay_hieu_luc"], r["can_cu_hieu_luc"] = r["ngay_ky"], x[:180]
            break
    # quan hệ
    minh, thay, sua = canon_doc_no(r["so_van_ban"]), [], []
    for i, x in enumerate(dong):
        if (
            re.search(r"hết hiệu lực|thay thế|bãi bỏ", x, re.I)
            and re.search(_NAY + r"|kể từ ngày", x, re.I)
            and not re.search(r"một phần|một số (?:điều|khoản)|trường hợp|dẫn chiếu", x, re.I)
        ):
            for y in [x] + dong[i + 1 : i + 12]:
                if y is not x and not re.match(r"[a-zđ]\)|[-–+]|\d\)", y):
                    break
                if (
                    re.search(
                        r"(?:Điều|Khoản|Điểm|Phụ lục|Mẫu|Chương|cụm từ|nội dung)\b",
                        y[: (m.start() if (m := DOC_NO.search(y)) else 0)],
                        re.I,
                    )
                    and y is not x
                ):
                    luu_y += [f"Có thể chỉ hết hiệu lực một phần: {z[0]}" for z in DOC_NO.finditer(y)]
                    continue
                thay += [z[0] for z in DOC_NO.finditer(y)]
    if re.search(r"sửa đổi|bổ sung", r["ten_van_ban"], re.I):
        sua = [z[0] for z in DOC_NO.finditer(r["ten_van_ban"])]

    def lk(ds, bo=()):
        return "; ".join(
            {canon_doc_no(z): z for z in ds if canon_doc_no(z) != minh and canon_doc_no(z) not in bo}.values()
        )

    r["thay_the_cho"] = lk(thay)
    r["sua_doi_cho"] = lk(sua, {canon_doc_no(z) for z in thay})
    r["ghi_chu"] = ". ".join(luu_y)
    return r


def _ten(stem: str, dong: list[str], r: dict) -> str:
    if r["kho"] == "B":
        for i, x in enumerate(dong[:60]):
            if x.strip().lower() == r["loai_van_ban"].lower():
                t = []
                for y in dong[i + 1 : i + 6]:
                    if re.match(r"Căn cứ|BỘ TRƯỞNG|CHÍNH PHỦ|QUỐC HỘI|Theo đề nghị", y):
                        break
                    t.append(y)
                if t:
                    s = " ".join(t)
                    return (s.capitalize() if s.isupper() else s)[:240]
    s = re.sub(
        r"^\W*" + r"[\W_]*".join(re.escape(w) for w in re.findall(r"\w+", r["so_van_ban"])) + r"[\W_]*",
        "",
        stem,
        flags=re.I,
    )
    return (s[:1].upper() + s[1:] if s else stem)[:240]


def ten_an_toan(s: str) -> str:
    p = Path(s.replace("\\", "/")).name
    a = re.sub(r"[^A-Za-z0-9]+", "-", strip_accents(Path(p).stem)).strip("-")[:60] or "tai-lieu"
    return a + Path(p).suffix.lower()
