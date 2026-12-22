"""API quản lý nguồn tài liệu: nhập thư mục, xem lại, duyệt, ngừng dùng, áp dụng vào trợ lý. Không gọi mã của Mini-HIS."""

from __future__ import annotations

import hashlib
import threading
from datetime import date

from fastapi import APIRouter, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from src.common.config import ROOT
from src.common.text_norm import canon_doc_no
from src.ingest import don_vi as dv
from src.ingest import nguon, ocr, run

router = APIRouter()
KHOA = threading.Lock()
MAX_FILE = 80 * 1024 * 1024
SUA_DUOC = (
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
    "thay_the_cho",
    "sua_doi_cho",
    "kieu_nap",
    "ghi_chu",
)


def _bao_ve(x_nguon: str = Header("")) -> None:
    """Trang web khác mở trong cùng trình duyệt không gửi được tiêu đề này, nên không sửa được nguồn."""
    if x_nguon != "1":
        raise HTTPException(403, "thiếu tiêu đề X-Nguon")


def _don_vi(request: Request, u: str) -> str:
    if u not in request.app.state.cfg["don_vi"]:
        raise HTTPException(404, f"đơn vị '{u}' chưa khai báo trong config.yaml")
    return u


def _tim(rows: list[dict], id_: str) -> dict:
    r = next((r for r in rows if r["id"] == id_), None)
    if not r:
        raise HTTPException(404, "không tìm thấy nguồn")
    return r


def _luu(rows: list[dict]) -> None:
    """Kiểm tra cả sổ trước khi ghi; sai thì không ghi gì."""
    tam = nguon.SO.with_suffix(".kiem")
    try:
        nguon.ghi(rows, tam)
        nguon.doc_so(tam)
        nguon.ghi(rows)
    except nguon.LoiSo as e:
        raise HTTPException(422, str(e)) from e
    finally:
        tam.unlink(missing_ok=True)


@router.get("/nguon")
def trang():
    return FileResponse(ROOT / "app/nguon.html", media_type="text/html; charset=utf-8")


@router.get("/api/nguon")
def danh_sach(request: Request, don_vi: str = "", ngay: date | None = None):
    cfg = request.app.state.cfg
    u, d = _don_vi(request, don_vi or cfg["kb_profile"]), ngay or date.today()
    man = request.app.state.manifest(u)
    trong_kho, loi = (
        {x["id"]: x["chunks"] for x in man.get("nguon", [])},
        {x["id"]: x["loi"] for x in man.get("loi", [])},
    )
    out = []
    for r in nguon.doc_so():
        if r["kho"] == "A" and r["don_vi"] not in (u, "chung"):
            continue
        tt, con = nguon.tinh_trang(r, d)
        out.append(
            {k: r[k] for k in nguon.COT if k != "sha256"}
            | {
                "tinh_trang": tt,
                "con_lai": con,
                "so_doan": trong_kho.get(r["id"], 0),
                "loi": loi.get(r["id"], ""),
                "da_kiem_tra": r["da_kiem_tra"],
                "co_file": bool(r["file"]) and (ROOT / r["file"]).exists(),
            }
        )
    return {
        "don_vi": u,
        "ds_don_vi": cfg["don_vi"],
        "ngay": d.isoformat(),
        "nguon": out,
        "kb_version": man.get("kb_version", ""),
        "can_ap_dung": man.get("ma_so_nguon") != nguon.ma_so_nguon(),
        "an_ten": nguon.AN_TEN.read_text(encoding="utf-8") if nguon.AN_TEN.exists() else "",
    }


def _nhap_mot(rows: list[dict], u: str, duong_dan: str, data: bytes) -> dict:
    ten = duong_dan.replace("\\", "/").split("/")[-1]
    kq = {"file": duong_dan}
    if ten.startswith((".", "~$")):
        return kq | {"ket_qua": "bo_qua", "ly_do": ""}
    if not any(ten.lower().endswith(x) for x in nguon.DUOI):
        return kq | {
            "ket_qua": "khong_doc",
            "ly_do": "chỉ đọc được .docx, .pdf (cả bản quét), .xlsx, .md, .txt; file .doc, .xls hãy lưu lại thành .docx, .xlsx",
        }
    if len(data) > MAX_FILE:
        return kq | {"ket_qua": "khong_doc", "ly_do": "file quá lớn (trên 80 MB)"}
    sha = hashlib.sha256(data).hexdigest()
    if cu := next(
        (r for r in rows if r["sha256"] == sha and (r["kho"] == "B" or r["don_vi"] in (u, "chung"))), None
    ):
        return kq | {"ket_qua": "da_co", "ly_do": f"trùng nội dung với {cu['so_van_ban']}"}
    nguon.KHO.mkdir(parents=True, exist_ok=True)
    p = nguon.KHO / f"{sha[:8]}-{nguon.ten_an_toan(ten)}"
    p.write_bytes(data)
    try:
        dong = dv.dong_chu(p)
        if not dong:
            raise dv.KhongDocDuoc("file không có nội dung chữ")
        tt = nguon.doan_thong_tin(ten, dong)
        n = dv.dem_chua_chot(p)
    except Exception as e:
        p.unlink(missing_ok=True)
        return kq | {
            "ket_qua": "khong_doc",
            "ly_do": str(e)[:200]
            if isinstance(e, dv.KhongDocDuoc)
            else f"không mở được file ({type(e).__name__})",
        }
    r = dict.fromkeys(nguon.COT, "") | tt
    an = nguon.ds_an_ten()
    r["ten_van_ban"] = nguon.an_ten(r["ten_van_ban"], an)
    if n:
        r["ghi_chu"] = ". ".join(
            filter(
                None,
                [r["ghi_chu"], f"Có {n} chỗ chưa chốt; hỏi vào các chỗ này trợ lý sẽ trả lời không biết"],
            )
        )
    if ocr.la_ban_quet(p):  # YC-TL-02.9, 02.10
        luu_y = [r["ghi_chu"], ocr.nhan_dang(p).ghi_chu(ocr.cau_hinh()["min_conf"])]
        if r["kho"] == "B":  # nhận dạng sai một chữ số trong ngày là trả lời sai mà vẫn trông đúng
            for k in ("ngay_ky", "ngay_hieu_luc", "ngay_het_hieu_luc", "can_cu_hieu_luc"):
                r[k] = ""
            luu_y.append(
                "Văn bản pháp quy bản quét: người kiểm tra tự ghi số hiệu, ngày ký, ngày hiệu lực theo bản gốc"
            )
        r["ghi_chu"] = ". ".join(filter(None, luu_y))
    # trùng số hiệu: file cho một dòng đang thiếu file, hoặc bản mới của tài liệu đã có
    trung = next((x for x in rows if canon_doc_no(x["so_van_ban"]) == canon_doc_no(r["so_van_ban"])), None)
    if trung and not trung["file"]:
        trung |= {
            "file": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
            "sha256": sha,
            "ten_goc": nguon.an_ten(duong_dan, an),
            "ngay_nhap": date.today().isoformat(),
            "su_dung": "cho_duyet",
            "kieu_nap": r["kieu_nap"] or trung["kieu_nap"],
        }
        for k in (
            "ten_van_ban",
            "ngay_ky",
            "ngay_hieu_luc",
            "can_cu_hieu_luc",
            "thay_the_cho",
            "sua_doi_cho",
        ):
            trung[k] = trung[k] or r[k]
        return kq | {
            "ket_qua": "bo_sung",
            "ly_do": f"bổ sung file cho {trung['so_van_ban']} đang thiếu",
            "id": trung["id"],
        }
    if trung:
        goc, i = r["so_van_ban"], 2
        r["thay_the_cho"] = "; ".join(nguon.tach(r["thay_the_cho"]) + [trung["so_van_ban"]])
        ung = (
            f"{goc} (bản {r['phien_ban']})"
            if r["phien_ban"] and r["phien_ban"] != trung["phien_ban"]
            else f"{goc} (bản 2)"
        )
        while any(canon_doc_no(x["so_van_ban"]) == canon_doc_no(ung) for x in rows):
            i += 1
            ung = f"{goc} (bản {i})"
        r["so_van_ban"] = ung
    r |= {
        "id": hashlib.sha256(f"{sha}{u}".encode()).hexdigest()[:10],
        "don_vi": "chung" if r["kho"] == "B" else u,
        "file": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
        "sha256": sha,
        "ten_goc": nguon.an_ten(duong_dan, an),
        "ngay_nhap": date.today().isoformat(),
        "su_dung": "cho_duyet",
    }
    rows.append(r)
    return kq | {
        "ket_qua": "moi",
        "ly_do": f"đề nghị thay cho {trung['so_van_ban']}" if trung else "",
        "id": r["id"],
    }


@router.post("/api/nguon/nhap")
async def nhap(
    request: Request,
    don_vi: str = Form(...),
    files: list[UploadFile] = File(...),
    paths: list[str] = Form([]),
    x_nguon: str = Header(""),
):
    _bao_ve(x_nguon)
    u = _don_vi(request, don_vi)
    data = [
        (paths[i] if i < len(paths) else (f.filename or ""), await f.read(MAX_FILE + 1))
        for i, f in enumerate(files)
    ]

    def lam():
        with KHOA:
            rows = nguon.doc_tho()
            kq = [_nhap_mot(rows, u, ten, d) for ten, d in data]
            _luu(rows)
            return kq

    return {"ket_qua": [k for k in await run_in_threadpool(lam) if k["ket_qua"] != "bo_qua"]}


class Sua(BaseModel):
    du_lieu: dict[str, str]
    duyet: bool = False
    nguoi_duyet: str = Field("", max_length=80)


@router.put("/api/nguon/{id_}")
def sua(id_: str, b: Sua, x_nguon: str = Header("")):
    _bao_ve(x_nguon)
    if la := set(b.du_lieu) - set(SUA_DUOC):
        raise HTTPException(422, f"không sửa được: {', '.join(sorted(la))}")
    with KHOA:
        rows = nguon.doc_tho()
        r = _tim(rows, id_)
        r |= {k: v.strip() for k, v in b.du_lieu.items()}
        if r["kho"] == "B":
            r["don_vi"] = "chung"
        if "ngay_het_hieu_luc" in b.du_lieu:  # trạng thái suy ra từ ngày, tránh hai chỗ nói khác nhau
            r["trang_thai_hieu_luc"] = (
                r["trang_thai_hieu_luc"]
                if r["trang_thai_hieu_luc"] == "het_hieu_luc_mot_phan" and not r["ngay_het_hieu_luc"]
                else ""
            )
        if b.duyet:
            _duyet(r, b.nguoi_duyet)
        _luu(rows)
    return {"ok": True}


def _duyet(r: dict, nguoi: str) -> None:
    if not nguoi.strip():
        raise HTTPException(422, "ghi tên người duyệt")
    if not r["file"]:
        raise HTTPException(422, f"{r['so_van_ban']}: chưa có file, hãy nhập file trước")
    r |= {"su_dung": "co", "nguoi_kiem_tra": nguoi.strip(), "ngay_kiem_tra": date.today().isoformat()}


class Loat(BaseModel):
    ids: list[str] = Field(min_length=1, max_length=1000)
    nguoi_duyet: str = Field("", max_length=80)
    ngay_hieu_luc: str = ""
    ngay_het_hieu_luc: str = ""


@router.post("/api/nguon/duyet")
def duyet(b: Loat, x_nguon: str = Header("")):
    """Duyệt nhiều nguồn. Ngày ghi ở đây chỉ điền vào chỗ đang trống, không ghi đè ngày riêng của từng tài liệu."""
    _bao_ve(x_nguon)
    with KHOA:
        rows = nguon.doc_tho()
        for i in b.ids:
            r = _tim(rows, i)
            if r["kho"] == "B" and r["file"] and not r["ngay_hieu_luc"] and ocr.la_ban_quet(ROOT / r["file"]):
                raise HTTPException(  # YC-TL-02.10: không dùng ngày chung của cả loạt cho bản quét
                    422,
                    f"{r['so_van_ban']}: bản quét, hãy đối chiếu bản gốc và ghi ngày hiệu lực riêng của văn bản này rồi mới duyệt",
                )
            r["ngay_hieu_luc"] = r["ngay_hieu_luc"] or b.ngay_hieu_luc
            r["ngay_het_hieu_luc"] = r["ngay_het_hieu_luc"] or b.ngay_het_hieu_luc
            _duyet(r, b.nguoi_duyet)
        _luu(rows)
    return {"ok": True, "so": len(b.ids)}


@router.post("/api/nguon/{id_}/ngung")
def ngung(id_: str, x_nguon: str = Header("")):
    _bao_ve(x_nguon)
    with KHOA:
        rows = nguon.doc_tho()
        r = _tim(rows, id_)
        r["su_dung"] = "co" if r["su_dung"] == "khong" else "khong"
        _luu(rows)
    return {"ok": True, "su_dung": r["su_dung"]}


@router.delete("/api/nguon/{id_}")
def bo(id_: str, x_nguon: str = Header("")):
    """Chỉ bỏ được nguồn chưa duyệt. Nguồn đã dùng thì ngừng dùng, để còn tra lại câu trả lời cũ."""
    _bao_ve(x_nguon)
    with KHOA:
        rows = nguon.doc_tho()
        r = _tim(rows, id_)
        if r["su_dung"] != "cho_duyet":
            raise HTTPException(409, "nguồn đã duyệt thì chỉ ngừng dùng, không bỏ được")
        _luu([x for x in rows if x["id"] != id_])
        p = ROOT / r["file"]
        if r["file"] and p.resolve().is_relative_to(nguon.KHO.resolve()):
            p.unlink(missing_ok=True)
    return {"ok": True}


@router.get("/api/nguon/{id_}/xem")
def xem(id_: str, request: Request):
    """Trợ lý sẽ đọc tài liệu này thành những đoạn nào. Nên xem trước khi duyệt."""
    r = _tim(nguon.doc_so(), id_)
    if not r["file"] or not (ROOT / r["file"]).exists():
        raise HTTPException(404, "chưa có file")
    try:
        got = run.doc_mot(r, request.app.state.cfg)
    except Exception as e:
        raise HTTPException(422, str(e)[:200]) from e
    return {
        "so_van_ban": r["so_van_ban"],
        "ten_van_ban": r["ten_van_ban"],
        "so_doan": len(got),
        "chua_chot": sum(c["content"].count(dv.CHUA_CHOT) for c in got),
        "doan": [{"label": c["citation_label"], "content": c["content"]} for c in got[:80]],
    }


class AnTen(BaseModel):
    noi_dung: str = Field("", max_length=4000)


@router.put("/api/nguon-an-ten")
def dat_an_ten(b: AnTen, x_nguon: str = Header("")):
    _bao_ve(x_nguon)
    with KHOA:
        nguon.KHO.mkdir(parents=True, exist_ok=True)
        nguon.AN_TEN.write_text(b.noi_dung.strip() + "\n", encoding="utf-8")
        an, rows = nguon.ds_an_ten(), nguon.doc_tho()
        for r in rows:
            if r["kho"] == "A":
                r["ten_van_ban"], r["ten_goc"] = (
                    nguon.an_ten(r["ten_van_ban"], an),
                    nguon.an_ten(r["ten_goc"], an),
                )
        _luu(rows)
    return {"ok": True}


@router.post("/api/nguon-ap-dung")
def ap_dung(request: Request, x_nguon: str = Header("")):
    """Dựng lại kho của các đơn vị rồi thay trợ lý đang chạy. Lỗi thì giữ nguyên kho cũ."""
    _bao_ve(x_nguon)
    st = request.app.state
    with KHOA:
        co = {
            r["don_vi"] for r in nguon.doc_so() if r["kho"] == "A" and r["file"] and r["su_dung"] == "co"
        } - {"chung"}
        out = {}
        for u in [u for u in st.cfg["don_vi"] if u in co or u == st.cfg["kb_profile"]]:
            try:
                m = run.nap(st.cfg, u)
            except SystemExit as e:
                raise HTTPException(422, str(e)) from e
            st.bots.pop(u, None)
            out[u] = {"kb_version": m["kb_version"], "so_chunk": m["so_chunk"], "loi": m["loi"]}
    return {"don_vi": out}
