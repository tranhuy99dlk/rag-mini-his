"""Nạp Kho B: văn bản pháp quy → chunk theo Điều/Khoản, Phụ lục/Mẫu số, và bảng chỉ tiêu XML."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from src.common.text_norm import clean, n_words

from .blocks import read_blocks

R_CHUONG = re.compile(r"^(Chương\s+[IVXLC]+|Mục\s+\d+)\b\.?\s*(.*)$", re.I)
R_DIEU = re.compile(r"^Điều\s+(\d+[a-z]?)\s*[.:]\s*(.*)$")
R_KHOAN = re.compile(r"^(\d{1,2})\s*\.\s+(.*)$")
R_PL = re.compile(r"^(PHỤ LỤC(?:\s+SỐ)?\s+[IVXLC\d]+|PHỤ LỤC)\b[.:]?\s*(.*)$")
R_MAU = re.compile(r"^(Mẫu số\s+\d+)\.\s+(.*)$")
R_FILL = re.compile(r"[.…_]{4,}")


_SYL = re.compile(
    r"^(?:ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdđghklmnpqrstvx])?[aeiouyàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]{1,3}(?:ch|ng|nh|[cmnpt])?$",
    re.I,
)


def garbled(s: str) -> bool:
    """Hai đoạn chữ in đè nhau trong PDF → nhiều âm tiết không hợp lệ tiếng Việt."""
    for ln in s.split("\n"):
        w = [x for x in re.findall(r"[^\W\d_]+", ln) if len(x) > 1 and not x.isupper()]
        bad = sum(not _SYL.match(x) for x in w)
        if bad >= 3 and bad / len(w) > 0.3:
            return True
    return False


def _undouble(s: str) -> str:
    """Ô gộp khi chuyển .doc → .docx đôi khi lặp nội dung hai lần liền nhau."""
    h = len(s) // 2
    return s[:h] if len(s) > 8 and len(s) % 2 == 0 and s[:h] == s[h:] else s


def _lines(path: Path) -> list[str]:
    out: list[str] = []
    for kind, _, val in read_blocks(path):
        if kind == "table":
            out += [
                "\u0001" + " | ".join(dict.fromkeys(_undouble(x.replace("\n", " ").strip()) for x in r if x))
                for r in val
                if any(r)
            ]
        else:
            out += [ln for ln in val.split("\n") if ln.strip()]
    return out


def _is_form_noise(s: str) -> bool:
    return bool(R_FILL.search(s)) or len(s.strip("\u0001 |.-–")) < 2


def _group(items: list[tuple[str, str]], max_words: int, min_words: int) -> list[list[tuple[str, str]]]:
    groups: list[list[tuple[str, str]]] = []
    size = 0
    for it in items:
        w = n_words(it[1])
        if groups and (size + w <= max_words) and size < max_words and (size < min_words or w < min_words):
            groups[-1].append(it)
            size += w
        else:
            groups.append([it])
            size = w
    return groups


def _range(keys: list[str]) -> str:
    keys = [k for k in dict.fromkeys(keys) if k]
    return keys[0] if len(keys) == 1 else f"{keys[0]}–{keys[-1]}" if keys else ""


def _mk(doc: dict, loc: str, title: str, text: str, meta: dict, n: int) -> dict:
    so = doc["so_van_ban"]
    head = f"{doc['loai_van_ban']} {so} – {doc['ten_van_ban']}"
    return {
        "chunk_id": "B:" + hashlib.sha256(f"{so}|{loc}|{n}".encode()).hexdigest()[:16],
        "kho": "B",
        "title": f"{so} – {loc}. {title}".strip(". "),
        "content": clean(f"{head}\n{loc}. {title}\n{text}"),
        "citation_label": f"[{so} – {loc}]",
        "meta": {
            k: doc.get(k, "")
            for k in (
                "so_van_ban",
                "loai_van_ban",
                "ten_van_ban",
                "co_quan_ban_hanh",
                "ngay_ky",
                "ngay_hieu_luc",
                "ngay_het_hieu_luc",
                "trang_thai_hieu_luc",
                "bi_thay_the_boi",
                "sua_doi_boi",
                "url_nguon",
            )
        }
        | {"da_kiem_tra": doc["da_kiem_tra"], "chunk_hieu_luc_tu": "", "chunk_hieu_luc_den": ""}
        | meta,
    }


def parse_legal(
    path: Path, doc: dict, max_words: int = 350, min_words: int = 60, phu_luc: bool = True
) -> list[dict]:
    chunks: list[dict] = []
    state, dieu, chuong, caps = "pre", None, "", False
    dieus: list[dict] = []
    pls: list[dict] = []
    for ln in _lines(path):
        raw = ln.lstrip("\u0001")
        m = R_PL.match(raw)
        if m and (state == "pl" or dieus) and n_words(raw) < 25:
            state = "pl"
            pls.append(
                {
                    "key": m[1].title().replace("Phụ Lục", "Phụ lục").replace("Số ", ""),
                    "title": m[2],
                    "lines": [],
                }
            )
            # số La Mã giữ chữ hoa
            pls[-1]["key"] = re.sub(r"\b[IVXLC]+\b", lambda x: x[0].upper(), pls[-1]["key"], flags=re.I)
            continue
        if state == "pl":
            if (mm := R_MAU.match(raw)) and n_words(raw) < 30:
                base = pls[-1]["key"].split(", ")[0]
                pls.append({"key": f"{base}, {mm[1]}", "title": mm[2], "lines": []})
                continue
            if not _is_form_noise(ln):
                pls[-1]["lines"].append(raw)
            continue
        if raw.startswith("Nơi nhận"):
            state = "sig"
            continue
        if state == "sig":
            continue
        if (m := R_DIEU.match(raw)) and (
            not dieus
            or int(re.match(r"\d+", m[1])[0]) == int(re.match(r"\d+", dieus[-1]["no"])[0]) + 1
            or m[1].startswith(dieus[-1]["no"])
        ):
            state = "dieu"
            dieu = {"no": m[1], "title": m[2], "chuong": chuong, "items": []}
            dieus.append(dieu)
            continue
        if m := R_CHUONG.match(raw):
            chuong, caps = m[1], True
            continue
        if caps and raw.isupper():  # tên chương nằm ở dòng riêng, không thuộc điều phía trước
            continue
        caps = False
        if state != "dieu" or dieu is None:
            continue
        k = R_KHOAN.match(raw)
        if k:
            last = [x[0] for x in dieu["items"] if x[0]]
            if int(k[1]) == (int(last[-1]) + 1 if last else 1):
                dieu["items"].append((k[1], raw))
                continue
        if dieu["items"]:
            key, t = dieu["items"][-1]
            dieu["items"][-1] = (key, t + "\n" + raw)
        else:
            dieu["items"].append(("", raw))

    for d in dieus:
        items = d["items"] or [("", d["title"])]
        # khoản quá dài: cắt ở điểm a), b)…
        split: list[tuple[str, str]] = []
        for key, t in items:
            if n_words(t) <= max_words:
                split.append((key, t))
                continue
            buf: list[str] = []
            for ln in t.split("\n"):
                if buf and n_words(" ".join(buf)) + n_words(ln) > max_words:
                    split.append((key, "\n".join(buf)))
                    buf = []
                buf.append(ln)
            split.append((key, "\n".join(buf)))
        total = sum(n_words(t) for _, t in split)
        groups = [split] if total <= max_words else _group(split, max_words, min_words)
        for i, g in enumerate(groups):
            keys = [k for k, _ in g if k]
            loc = f"Điều {d['no']}" + (f", Khoản {_range(keys)}" if keys and len(groups) > 1 else "")
            chunks.append(
                _mk(
                    doc,
                    loc,
                    d["title"],
                    "\n".join(t for _, t in g),
                    {"dieu": d["no"], "khoan": keys, "chuong": d["chuong"], "phu_luc": ""},
                    i,
                )
            )
    for p in pls if phu_luc else []:
        if not p["lines"]:
            continue
        title = p["title"] or next((x for x in p["lines"] if n_words(x) < 40), "")
        for i, g in enumerate(_group([("", x) for x in p["lines"]], 180, 180)):
            body = "\n".join(t for _, t in g)
            if n_words(body) >= 12:
                chunks.append(
                    _mk(
                        doc,
                        p["key"],
                        title,
                        body,
                        {"dieu": "", "khoan": [], "chuong": "", "phu_luc": p["key"]},
                        i,
                    )
                )
    return chunks


def _stream_text(pg, box: tuple) -> str:
    """Đọc ô bị in đè theo thứ tự vẽ chữ trong PDF thay vì theo toạ độ, để tách hai đoạn chồng nhau."""
    x0, top, x1, bottom = box
    out, prev = [], None
    for ch in pg.chars:
        cx, cy = (ch["x0"] + ch["x1"]) / 2, (ch["top"] + ch["bottom"]) / 2
        if not (x0 <= cx <= x1 and top <= cy <= bottom):
            continue
        if prev is not None:
            if abs(ch["top"] - prev["top"]) > 3:
                out.append("\n")
            elif ch["x0"] - prev["x1"] > 1.2 and out[-1] != " " and ch["text"] != " ":
                out.append(" ")
        out.append(ch["text"])
        prev = ch
    return "".join(out)


def parse_xml_table(path: Path, doc: dict, max_words: int = 350) -> list[dict]:
    """Bảng chỉ tiêu dữ liệu XML (QĐ 130 và văn bản sửa đổi): mỗi chỉ tiêu một chunk, chỉ tiêu ngắn gộp liền kề."""
    import pdfplumber

    bang, ten_bang = "Bảng chỉ tiêu trạng thái KBCB", "Chỉ tiêu dữ liệu về trạng thái khám bệnh, chữa bệnh"
    rows: list[dict] = []
    with pdfplumber.open(str(path)) as pdf:
        for pg in pdf.pages:
            heads = [
                (w["top"], w["text"]) for w in pg.extract_text_lines() if re.match(r"^Bảng \d+\. ", w["text"])
            ]
            tables = pg.find_tables()
            overlap = any(
                x and garbled(x) for tb in tables for r in tb.extract() for x in r
            )  # trang có chữ in đè
            for tb in tables:
                hs = [t for y, t in heads if y < tb.bbox[1] + 2]
                if hs:
                    m = re.match(r"^(Bảng \d+)\. (.*)", hs[-1])
                    bang, ten_bang = m[1], m[2]
                for r, row in zip(tb.extract(), tb.rows, strict=True):
                    r = [
                        _stream_text(pg, box) if x and box and garbled(x) else x
                        for x, box in zip(r, row.cells, strict=True)
                    ]
                    c = [clean((x or "")).strip() for x in r] + [""] * (6 - len(r))
                    code = c[1].replace("\n", "").replace(" ", "")
                    if c[0].lower() == "stt" or "Chỉ tiêu" in c[1]:
                        continue
                    if not c[0] and rows and not re.fullmatch(r"[A-Z][A-Z0-9_]+", code):  # dòng tràn trang
                        rows[-1]["dg"] += "\n" + c[4]
                        rows[-1]["sd"] += "\n" + c[5]
                        continue
                    rows.append(
                        {
                            "bang": bang,
                            "ten": ten_bang,
                            "stt": c[0],
                            "code": code,
                            "kieu": c[2].replace("\n", " "),
                            "kt": c[3].replace("\n", " "),
                            "dg": c[4],
                            "sd": c[5],
                            "loi": overlap,
                        }
                    )
    chunks: list[dict] = []
    buf: list[dict] = []

    def text(r: dict) -> str:
        join = lambda s: re.sub(r"\n(?![-+])", " ", s).strip()  # noqa: E731
        t = f"Chỉ tiêu {r['stt']}: {r['code']} (kiểu {r['kieu']}, tối đa {r['kt']}): {join(r['dg'])}"
        return t + (f"\nĐính chính, sửa đổi, bổ sung: {join(r['sd'])}" if r["sd"].strip() else "")

    def flush() -> None:
        if not buf:
            return
        b = buf[0]
        stt = _range([r["stt"] for r in buf])
        chunks.append(
            _mk(
                doc,
                f"{b['bang']}, chỉ tiêu {stt}",
                f"{b['ten']}: {', '.join(r['code'] for r in buf)}",
                "\n".join(text(r) for r in buf),
                {
                    "dieu": "",
                    "khoan": [],
                    "chuong": "",
                    "phu_luc": b["bang"],
                    "chi_tieu": [r["code"] for r in buf],
                    "can_doi_chieu": any(r["loi"] for r in buf),
                },
                0,
            )
        )
        buf.clear()

    for r in rows:
        w = n_words(text(r))
        if buf and (
            buf[0]["bang"] != r["bang"]
            or w >= 35
            or n_words(text(buf[-1])) >= 35
            or sum(n_words(text(x)) for x in buf) + w > 140
        ):
            flush()
        buf.append(r)
    flush()
    return chunks
