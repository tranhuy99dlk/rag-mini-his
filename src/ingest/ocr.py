"""Nhận dạng chữ cho PDF ảnh quét, chạy cục bộ bằng Tesseract (ADR-0008).

Tesseract là công cụ cài ngoài (brew install tesseract tesseract-lang), gọi bằng subprocess, không thêm thư viện Python.
Trang được chuyển thành ảnh bằng pypdfium2, thư viện pdfplumber đã kéo theo. Không gọi mạng.
Trang có độ tin cậy dưới ngưỡng không được nạp và được báo lại để người quản lý đối chiếu bản gốc.
"""

from __future__ import annotations

import csv
import hashlib
import io
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from src.common.config import load_config
from src.common.text_norm import clean

GHI_CHU = "Chữ nhận dạng từ bản quét (OCR): đối chiếu với bản gốc trước khi duyệt"
NGUONG_CHU = 40  # dưới 40 ký tự mỗi trang thì coi PDF là ảnh quét


class KhongDocDuoc(ValueError):
    pass


@dataclass
class KetQua:
    trang: list[list[str]] = field(default_factory=list)  # chữ từng trang đã nạp; trang bỏ thì là []
    tin_cay: list[float] = field(default_factory=list)  # 0–100, trung bình theo từ
    bo: list[int] = field(default_factory=list)  # số trang (từ 1) bị bỏ vì quá mờ

    def ghi_chu(self, nguong: float) -> str:
        if not self.bo:
            return GHI_CHU
        return f"{GHI_CHU}. Không nạp trang {', '.join(map(str, self.bo))} vì độ tin cậy dưới {nguong:g}"


def it_chu(trang: list[list[str]]) -> bool:
    return sum(len(" ".join(t)) for t in trang) < NGUONG_CHU * max(1, len(trang))


def chu_pdf(path: Path) -> list[list[str]]:
    """Chữ có sẵn trong PDF, theo trang."""
    import pdfplumber

    with pdfplumber.open(str(path)) as pdf:
        return [
            [
                t
                for ln in (pg.filter(lambda o: o.get("upright", True)).extract_text() or "").splitlines()
                if (t := clean(ln))
            ]
            for pg in pdf.pages
        ]


def la_ban_quet(path: Path) -> bool:
    """PDF không có lớp chữ. Tính lại từ file mỗi lần, nên không ai sửa tay được dấu này trong sổ."""
    return Path(path).suffix.lower() == ".pdf" and it_chu(chu_pdf(path))


def cau_hinh() -> dict:
    return load_config()["ocr"]


def _tesseract(png: Path, c: dict) -> str:
    """Chạy Tesseract, trả bảng TSV từng từ kèm độ tin cậy."""
    lenh = shutil.which(c["lenh"])
    if not lenh:
        raise KhongDocDuoc(
            "file PDF là ảnh quét nhưng máy chưa cài công cụ nhận dạng chữ Tesseract "
            "(brew install tesseract tesseract-lang); hoặc dùng bản Word, PDF có chữ"
        )
    try:
        p = subprocess.run(
            [lenh, str(png), "stdout", "-l", c["lang"], "--psm", str(c["psm"]), "tsv"],
            capture_output=True,
            text=True,
            timeout=c["timeout_s"],
        )
    except subprocess.TimeoutExpired as e:
        raise KhongDocDuoc(f"nhận dạng chữ quá {c['timeout_s']} giây cho một trang") from e
    if p.returncode != 0:
        if "Failed loading language" in p.stderr or "Error opening data file" in p.stderr:
            raise KhongDocDuoc(f"Tesseract thiếu gói ngôn ngữ '{c['lang']}' (brew install tesseract-lang)")
        raise KhongDocDuoc(f"Tesseract báo lỗi: {p.stderr.strip()[:150]}")
    return p.stdout


def dong_tu_tsv(tsv: str) -> tuple[list[str], float]:
    """Ghép từ thành dòng theo (khối, đoạn, dòng); độ tin cậy là trung bình các từ có chữ."""
    dong: dict[tuple, list[str]] = {}
    conf: list[float] = []
    for r in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        t = (r.get("text") or "").strip()
        if r.get("level") != "5" or not t or float(r.get("conf") or -1) < 0:
            continue
        dong.setdefault((int(r["block_num"]), int(r["par_num"]), int(r["line_num"])), []).append(t)
        conf.append(float(r["conf"]))
    return [x for k in sorted(dong) if (x := clean(" ".join(dong[k])))], (
        sum(conf) / len(conf) if conf else 0.0
    )


def _anh_trang(path: Path, dpi: int):
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(str(path))
    try:
        for i in range(len(pdf)):
            yield pdf[i].render(scale=dpi / 72).to_pil()
    finally:
        pdf.close()


@lru_cache(maxsize=16)
def _nhan_dang(path: str, sha: str, c_json: tuple) -> KetQua:
    c = dict(c_json)
    kq = KetQua()
    with tempfile.TemporaryDirectory() as d:
        for i, img in enumerate(_anh_trang(Path(path), c["dpi"]), 1):
            png = Path(d) / f"{i}.png"
            img.save(png)
            dong, tc = dong_tu_tsv(_tesseract(png, c))
            kq.tin_cay.append(round(tc, 1))
            if dong and tc >= c["min_conf"]:
                kq.trang.append(dong)
            else:
                kq.trang.append([])
                kq.bo.append(i)
    if not any(kq.trang):
        raise KhongDocDuoc(
            f"file PDF là ảnh quét nhưng các trang quá mờ (độ tin cậy dưới {c['min_conf']:g}); cần bản quét rõ hơn"
        )
    return kq


def nhan_dang(path: Path) -> KetQua:
    """Nhận dạng cả file, có nhớ theo nội dung: nhập, đếm chỗ chưa chốt, cắt đoạn chỉ chạy Tesseract một lần."""
    c = cau_hinh()
    if not c["enabled"]:
        raise KhongDocDuoc("file PDF là ảnh quét, nhận dạng chữ đang tắt (config.yaml → ocr.enabled)")
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return _nhan_dang(str(path), sha, tuple(sorted(c.items())))


def xoa_nho() -> None:
    _nhan_dang.cache_clear()
