"""Chuẩn hóa tiếng Việt DÙNG CHUNG cho lúc lập chỉ mục và lúc truy vấn (NGUYEN_TAC 4.2)."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

_DASH = re.compile(r"[\u2010-\u2015\u2212]")
_WS = re.compile(r"[ \t\u00a0]+")

# 26/2025/TT-BYT, 188/2025/NĐ-CP, 37/2015/TTLT-BYT-BTC, 15/2023/QH15, 130/QĐ-BYT
DOC_NO = re.compile(
    r"\b(\d{1,5})(?:/(\d{4}))?/((?:TTLT|TT|QĐ|QD|NĐ|ND|CT|NQ|VBHN)-[A-ZĐ]{2,6}(?:-[A-ZĐ]{2,6})?|QH\d{1,2})\b"
)
# "Quyết định 130", "TT 26/2025", "thông tư số 13 năm 2025"
_KIND = {
    "thông tư liên tịch": "ttlt",
    "thông tư": "tt",
    "tt": "tt",
    "quyết định": "qđ",
    "qđ": "qđ",
    "qd": "qđ",
    "nghị định": "nđ",
    "nđ": "nđ",
    "nd": "nđ",
}
_SHORT = re.compile(
    r"\b(thông tư liên tịch|thông tư|quyết định|nghị định|tt|qđ|qd|nđ)\s*(?:số\s*)?(\d{1,5})(?:(?:/|\s+năm\s+)(\d{4}))?\b",
    re.I,
)
_PROTECT = re.compile(
    r"qt-sim-\d+(?:\.\d+)*|qt-\d+(?:\.\d+)*|\b(?:bk|ui|dt)-\d{2}\b|\b[a-z]\d{2}(?:\.\d{1,2})?\b|\b[a-z]+(?:_[a-z0-9]+)+\b",
    re.I,
)
_WORD = re.compile(r"[0-9a-zà-ỹđ_]+", re.I)

STOP = set(
    """và là của có được cho các những một thì mà ở tại theo với để khi như này đó về từ đến trong trên dưới
ra vào bị do bởi nếu hay hoặc cũng đã đang sẽ rồi tôi em anh chị mình bạn ạ nhé à thế sao gì nào ai đâu bao_giờ
làm_sao như_thế_nào thế_nào vì_sao tại_sao cần muốn phải hãy xin vui_lòng giúp cách không""".split()
)


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def clean(s: str) -> str:
    """NFC, thống nhất gạch ngang, gộp khoảng trắng, giữ xuống dòng."""
    s = _DASH.sub("–", nfc(s)).replace("\u200b", "").replace("\ufeff", "")
    return "\n".join(_WS.sub(" ", ln).strip() for ln in s.splitlines()).strip()


def strip_accents(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def has_accents(s: str) -> bool:
    return strip_accents(nfc(s)) != nfc(s)


def doc_refs(text: str) -> list[tuple[str, str, str | None]]:
    """Trả về [(loại, số, năm|None)] cho mọi cách gọi văn bản trong câu."""
    text = _DASH.sub("-", nfc(text))
    out: list[tuple[str, str, str | None]] = []
    for m in DOC_NO.finditer(text):
        kind = m[3].split("-")[0].lower().replace("qd", "qđ").replace("nd", "nđ")
        out.append((kind, str(int(m[1])), m[2]))
    for m in _SHORT.finditer(DOC_NO.sub(" ", text)):
        out.append((_KIND[m[1].lower()], str(int(m[2])), m[3]))
    return list(dict.fromkeys(out))


def full_doc_numbers(text: str) -> list[str]:
    """Số hiệu đầy đủ xuất hiện trong văn bản, chuẩn hóa QD→QĐ, ND→NĐ."""
    text = _DASH.sub("-", nfc(text))
    return list(dict.fromkeys(canon_doc_no(m[0]) for m in DOC_NO.finditer(text)))


def canon_doc_no(s: str) -> str:
    s = _DASH.sub("-", nfc(s)).strip().upper()
    s = re.sub(r"/QD-", "/QĐ-", s)
    s = re.sub(r"/ND-", "/NĐ-", s)
    return re.sub(r"^0+(\d)", r"\1", s)


@lru_cache(maxsize=1)
def _pyvi():
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        from pyvi import ViTokenizer

    return ViTokenizer.tokenize


def tokenize(text: str, segmenter: str = "pyvi", accents: bool = True) -> list[str]:
    """Token cho BM25: giữ nguyên số hiệu văn bản, mã QT, mã ICD, tên trường XML; thêm token chuẩn doc:tt:26."""
    text = _DASH.sub("-", nfc(text))
    toks: list[str] = []
    for kind, no, year in doc_refs(text):
        toks.append(f"doc:{kind}:{no}")
        if year:
            toks.append(f"doc:{kind}:{no}:{year}")
    low = DOC_NO.sub(" ", text).lower()
    toks += [m[0] for m in _PROTECT.finditer(low)]
    low = _PROTECT.sub(" ", low)
    if not accents:
        return toks + [w for w in _WORD.findall(strip_accents(low))]
    if segmenter == "pyvi":
        low = " \n ".join(_pyvi()(ln) for ln in low.splitlines() if ln.strip())
    words = [w.strip("_") for w in _WORD.findall(low)]
    out = []
    for w in words:
        if not w or w in STOP:
            continue
        out.append(w)
        if "_" in w:  # thêm âm tiết rời để chịu được lệch tách từ giữa câu hỏi và tài liệu
            out += [p for p in w.split("_") if p and p not in STOP]
    return toks + out


def n_words(s: str) -> int:
    return len(s.split())


_CODE = re.compile(r"\b(?:BK|UI|DT|NB|XM)-\d{2}\b", re.I)


def sections(content: str) -> list[str]:
    """Tách chunk gộp thành từng quy trình hoặc từng mục."""
    p = re.split(r"\n(?=QT-(?:[A-Z]+-)?\d+\.\d+|Mục \d+(?:\.\d+)*\.|(?:Phụ lục|Điều) [\dIVXLC]+\. )", content)
    if len(p) > 1 and not re.match(
        r"QT-|Mục |Phụ lục |Điều ", p[0]
    ):  # dòng tên tài liệu ở đầu đoạn không phải là một mục
        p = p[1:]
    return p


def best_section(q: str, content: str) -> str:
    """Chunk gộp nhiều quy trình: chọn quy trình khớp câu hỏi nhất, để không lấy nhầm bước hay căn cứ của quy trình bên cạnh."""
    codes = {m.upper() for m in _CODE.findall(q)}
    fields = set(re.findall(r"\b[A-Z]{1,}(?:_[A-Z0-9]+)+\b", q))
    words = {w for w in re.findall(r"\w+", strip_accents(q).lower()) if len(w) > 1}

    def key(p: str) -> tuple[int, int, int]:
        return (
            len(fields & set(re.findall(r"\b[A-Z]{1,}(?:_[A-Z0-9]+)+\b", p))),
            len(codes & set(_CODE.findall(p.split("\n", 1)[0]))),
            len(words & set(re.findall(r"\w+", strip_accents(p).lower()))),
        )

    return max(sections(content), key=key).strip()
