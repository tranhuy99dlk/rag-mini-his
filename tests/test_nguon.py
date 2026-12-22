"""Nhập thư mục trên web, duyệt, hiệu lực, thay thế, và trợ lý nói không biết khi tài liệu chưa rõ."""

import shutil
from datetime import date

import docx
import pytest
from fastapi.testclient import TestClient

from src.api.main import create_app
from src.common.config import ROOT, load_config
from src.common.pii import scrub
from src.ingest import don_vi as dv
from src.ingest import nguon
from src.retrieval.dap_an import ca_nhan, loai_can

H = {"X-Nguon": "1"}


def quy_trinh(p, ma="QT.THU.01", ban="1.0", gio="24", ngay="Ngày ban hành: 05/01/2026", them=()):
    d = docx.Document()
    for x in (
        "BỆNH VIỆN MẪU SỐ MỘT",
        "QUY TRÌNH",
        f"Mã số: {ma}",
        f"Lần ban hành: {ban}",
        ngay,
        "Soạn thảo: Người Soạn Thảo",
    ):
        d.add_paragraph(x)
    d.add_heading("1. MỤC ĐÍCH", 1)
    d.add_paragraph("1.1. Thống nhất cách bàn giao tủ thuốc trực giữa các ca trực tại Bệnh viện Mẫu Số Một.")
    d.add_heading("2. TÀI LIỆU THAM KHẢO", 1)
    d.add_paragraph("Luật An ninh mạng số 116/2025/QH15 (có hiệu lực từ ngày 01/7/2026);")
    d.add_heading("3. NỘI DUNG THỰC HIỆN", 1)
    d.add_paragraph(
        f"3.1. Điều dưỡng trưởng kiểm kê tủ thuốc trực chậm nhất {gio} giờ sau khi nhận bàn giao."
    )
    d.add_paragraph("3.2. Khoa Dược đối chiếu sổ tủ thuốc trực trong [xx] ngày làm việc.")
    d.add_paragraph("3.3. Bấm [Lưu và Ký số] để kết thúc bàn giao tủ thuốc trực.")
    for x in them:
        d.add_paragraph(x)
    d.save(p)
    return p


@pytest.fixture
def web(tmp_path, monkeypatch):
    """Sổ, kho file, kho đã nạp đều nằm trong thư mục tạm; không đụng dữ liệu thật."""
    monkeypatch.setattr(nguon, "SO", tmp_path / "nguon.csv")
    monkeypatch.setattr(nguon, "KHO", tmp_path / "nguon")
    monkeypatch.setattr(nguon, "AN_TEN", tmp_path / "nguon/an_ten.txt")
    monkeypatch.setenv("KHO_DIR", str(tmp_path / "kho"))
    monkeypatch.setenv("TROLY_LOG_DB", str(tmp_path / "log.sqlite"))
    monkeypatch.setenv("TRO_LY_KHOA_SIM", "khoa-sim")  # hai HIS, mỗi HIS một khóa (09_API mục 7)
    monkeypatch.setenv("TRO_LY_KHOA_BV", "khoa-bv")
    goc = [r for r in nguon.doc_tho(ROOT / "data/registry/nguon.csv") if r["so_van_ban"] == "HDSD-MINI-HIS"]
    nguon.ghi(goc)
    (tmp_path / "kho").mkdir()
    shutil.copytree(ROOT / "data/processed/sim", tmp_path / "kho/sim")
    with TestClient(create_app(load_config("demo"))) as c:
        yield c


def nhap(c, *files, ten=None):
    r = c.post(
        "/api/nguon/nhap",
        headers=H,
        data={"don_vi": "bv", "paths": [ten or f"thu muc/{f.name}" for f in files]},
        files=[("files", (f.name, f.read_bytes())) for f in files],
    )
    assert r.status_code == 200, r.text
    return r.json()["ket_qua"]


def ds(c, **q):
    return {r["so_van_ban"]: r for r in c.get("/api/nguon", params={"don_vi": "bv"} | q).json()["nguon"]}


def duyet(c, *ids, tu="2026-01-05"):
    return c.post(
        "/api/nguon/duyet",
        headers=H,
        json={"ids": list(ids), "nguoi_duyet": "Người Kiểm Tra", "ngay_hieu_luc": tu},
    )


def ap(c):
    r = c.post("/api/nguon-ap-dung", headers=H)
    assert r.status_code == 200, r.text


def hoi(c, q, **k):
    return c.post("/api/ask", json={"question": q, "don_vi": "bv"} | k).json()


def test_import_review_ask(web, tmp_path):
    kq = nhap(web, quy_trinh(tmp_path / "QT.THU.01 - Bàn giao tủ thuốc trực.docx"))
    assert kq[0]["ket_qua"] == "moi"
    r = ds(web)["QT.THU.01"]
    assert r["tinh_trang"] == "cho_duyet" and r["ngay_ky"] == "2026-01-05" and r["phien_ban"] == "1.0"
    assert not r["ngay_hieu_luc"], "không được lấy ngày hiệu lực của luật nêu trong tài liệu tham khảo"
    assert (
        web.post(
            "/api/ask", json={"question": "Kiểm kê tủ thuốc trực trong bao lâu?", "don_vi": "bv"}
        ).status_code
        == 409
    )  # chưa duyệt thì chưa dùng
    assert duyet(web, r["id"], tu="").status_code == 422  # thiếu ngày hiệu lực
    assert duyet(web, r["id"]).status_code == 200
    ap(web)
    a = hoi(web, "Kiểm kê tủ thuốc trực chậm nhất bao lâu sau khi nhận bàn giao?")
    assert (
        not a["refused"]
        and "24 giờ" in a["answer"]
        and a["citations"][0]["label"].startswith("[QT.THU.01 – Mục 3")
    )
    assert "Người Soạn Thảo" not in "".join(
        x["content"] for x in web.get(f"/api/nguon/{r['id']}/xem").json()["doan"]
    )


def test_says_dont_know(web, tmp_path):
    k = nhap(web, quy_trinh(tmp_path / "a.docx"))
    duyet(web, k[0]["id"])
    ap(web)
    a = hoi(web, "Khoa Dược đối chiếu sổ tủ thuốc trực trong bao nhiêu ngày làm việc?")  # tài liệu ghi [xx]
    assert (
        a["refused"]
        and a["answer"].startswith("Tôi không biết")
        and any("chưa chốt" in w for w in a["warnings"])
    )
    for q in (
        "Tủ thuốc trực giá bao nhiêu tiền?",
        "Giám đốc bệnh viện tên gì?",
        "Căng tin mở cửa lúc mấy giờ?",
    ):
        assert hoi(web, q)["refused"], q


def test_new_version_replaces_old(web, tmp_path):
    a = nhap(web, quy_trinh(tmp_path / "v1.docx"))[0]
    duyet(web, a["id"])
    b = nhap(web, quy_trinh(tmp_path / "v2.docx", ban="2.0", gio="12"))[0]
    assert ds(web)["QT.THU.01 (bản 2.0)"]["thay_the_cho"] == "QT.THU.01"
    assert ds(web)["QT.THU.01"]["tinh_trang"] == "dang_hieu_luc"  # bản mới chưa duyệt thì bản cũ vẫn dùng
    duyet(web, b["id"], tu="2026-06-01")
    d = ds(web)
    assert (
        d["QT.THU.01"]["tinh_trang"] == "het_hieu_luc"
        and d["QT.THU.01"]["bi_thay_the_boi"] == "QT.THU.01 (bản 2.0)"
        and d["QT.THU.01"]["ngay_het_hieu_luc"] == "2026-06-01"
    )
    assert ds(web, ngay="2026-03-01")["QT.THU.01"]["tinh_trang"] in ("dang_hieu_luc", "sap_het_han")
    ap(web)
    q = "Kiểm kê tủ thuốc trực chậm nhất bao lâu sau khi nhận bàn giao?"
    assert "12 giờ" in hoi(web, q)["answer"] and "24 giờ" in hoi(web, q, as_of_date="2026-03-01")["answer"]


def test_expired_unit_document_not_used(web, tmp_path):
    k = nhap(web, quy_trinh(tmp_path / "a.docx"))[0]
    web.put(
        f"/api/nguon/{k['id']}",
        headers=H,
        json={
            "du_lieu": {"ngay_hieu_luc": "2024-01-01", "ngay_het_hieu_luc": "2025-01-01"},
            "duyet": True,
            "nguoi_duyet": "X",
        },
    )
    ap(web)
    a = hoi(web, "Kiểm kê tủ thuốc trực chậm nhất bao lâu sau khi nhận bàn giao?")
    assert a["refused"] and any("đã hết hiệu lực" in w for w in a["warnings"])


def test_hide_names(web, tmp_path):
    web.put("/api/nguon-an-ten", headers=H, json={"noi_dung": "Bệnh viện Mẫu - Số Một"})
    k = nhap(web, quy_trinh(tmp_path / "Quy trình Bệnh viện Mẫu Số Một.docx"))[0]
    duyet(web, k["id"])
    ap(web)
    kho = (tmp_path / "kho/bv/chunks.jsonl").read_text(encoding="utf-8")
    assert (
        "Mẫu Số Một" not in kho
        and "tại Bệnh viện." in kho
        and "Mẫu Số Một" not in nguon.SO.read_text(encoding="utf-8")
    )


def test_import_guards(web, tmp_path):
    f = quy_trinh(tmp_path / "a.docx")
    assert (
        web.post(
            "/api/nguon/nhap", data={"don_vi": "bv"}, files=[("files", ("a.docx", f.read_bytes()))]
        ).status_code
        == 403
    )
    assert nhap(web, f, ten="../../../etc/a.docx")[0]["ket_qua"] == "moi"
    assert (
        all(p.resolve().is_relative_to(tmp_path) for p in nguon.KHO.iterdir())
        and not (ROOT.parent / "etc").exists()
    )
    assert nhap(web, f)[0]["ket_qua"] == "da_co"
    (tmp_path / "hong.docx").write_bytes(b"khong phai docx")
    (tmp_path / "anh.jpg").write_bytes(b"x")
    assert [k["ket_qua"] for k in nhap(web, tmp_path / "hong.docx", tmp_path / "anh.jpg")] == [
        "khong_doc",
        "khong_doc",
    ]
    i = ds(web)["QT.THU.01"]["id"]
    assert (
        web.put(f"/api/nguon/{i}", headers=H, json={"du_lieu": {"ngay_hieu_luc": "31/12/2026"}}).status_code
        == 422
    )
    assert web.put(f"/api/nguon/{i}", headers=H, json={"du_lieu": {"file": "/etc/passwd"}}).status_code == 422
    assert (
        web.put(f"/api/nguon/{i}", headers=H, json={"du_lieu": {"thay_the_cho": "QT.THU.01"}}).status_code
        == 422
    )
    assert web.delete(f"/api/nguon/{i}", headers=H).status_code == 200 and "QT.THU.01" not in ds(web)


def test_legal_document_details():
    r = nguon.doan_thong_tin(
        "x.docx",
        [
            "BỘ Y TẾ",
            "Số: 99/2026/TT-BYT",
            "Hà Nội, ngày 10 tháng 3 năm 2026",
            "THÔNG TƯ",
            "Quy định thử nghiệm",
            "Căn cứ Luật số 15/2023/QH15 có hiệu lực từ ngày 01 tháng 01 năm 2024;",
            "1. Thông tư này có hiệu lực thi hành kể từ ngày 01 tháng 5 năm 2026.",
            "2. Các văn bản sau hết hiệu lực kể từ ngày Thông tư này có hiệu lực:",
            "a) Thông tư số 11/2020/TT-BYT ngày 01/01/2020;",
            "b) Điều 3 Thông tư số 12/2021/TT-BYT;",
        ],
    )
    assert (r["kho"], r["so_van_ban"], r["ngay_ky"], r["ngay_hieu_luc"], r["thay_the_cho"]) == (
        "B",
        "99/2026/TT-BYT",
        "2026-03-10",
        "2026-05-01",
        "11/2020/TT-BYT",
    )
    assert "một phần: 12/2021/TT-BYT" in r["ghi_chu"]


def test_register_status():
    r = dict.fromkeys(nguon.COT, "") | {
        "kho": "A",
        "so_van_ban": "X",
        "su_dung": "co",
        "file": "x",
        "ngay_hieu_luc": "2026-01-01",
        "loai_van_ban": "Quy trình",
    }
    d = date(2026, 6, 1)
    assert nguon.tinh_trang(r, d) == ("dang_hieu_luc", None)
    assert nguon.tinh_trang(r | {"ngay_het_hieu_luc": "2026-06-20"}, d) == ("sap_het_han", 19)
    assert (
        nguon.tinh_trang(r | {"ngay_het_hieu_luc": "2026-06-01"}, d)[0] == "het_hieu_luc"
    )  # ngày hết hiệu lực là ngày đầu tiên không còn dùng
    assert nguon.tinh_trang(r | {"ngay_hieu_luc": "2026-07-01"}, d)[0] == "chua_hieu_luc"
    nguon.doc_so(ROOT / "data/registry/nguon.csv")


@pytest.mark.parametrize(
    "s,n",
    [
        ("trong [xx] giờ", 1),
        ("[02] ngày làm việc", 1),
        ("Hằng [quý], Phòng", 1),
        ("không quá [24 giờ: Bệnh viện xác nhận]", 1),
        ("nhấn [Lưu và Ký số]", 0),
        ("[Xác nhận đã thực hiện]", 0),
        ("[Lưu và ký xác nhận ban đầu]", 0),
        ("theo tài liệu [12]", 0),
    ],
)
def test_blank_markers(s, n):
    assert dv.CHO_TRONG.sub(dv.CHUA_CHOT, s).count(dv.CHUA_CHOT) == n


def test_question_types():
    assert (
        loai_can("Bàn giao trong bao lâu?")[1] == "thời hạn"
        and loai_can("Giá giường bao nhiêu?")[1] == "số tiền"
        and loai_can("Ai ký phiếu?") is None
    )
    assert ca_nhan("Giám đốc bệnh viện tên gì?") and not ca_nhan("Giám đốc ký phiếu nào?")
    assert (
        scrub("Lương điều dưỡng là bao nhiêu?")[0] == "Lương điều dưỡng là bao nhiêu?"
        and "Nguyễn Văn An" not in scrub("Bệnh nhân Nguyễn Văn An")[0]
    )


def test_each_his_sees_only_its_documents(web, tmp_path):
    """TC-TH-01.3: khóa quyết định bộ tài liệu; khóa của HIS này không mở được tài liệu của HIS kia."""
    nhap(web, quy_trinh(tmp_path / "QT.THU.01 - Bàn giao tủ thuốc trực.docx"))
    assert duyet(web, ds(web)["QT.THU.01"]["id"]).status_code == 200
    ap(web)
    q = {"question": "Kiểm kê tủ thuốc trực chậm nhất bao lâu sau khi nhận bàn giao?"}
    bv = web.post("/api/v1/ask", json=q, headers={"X-API-Key": "khoa-bv"}).json()
    assert bv["citations"][0]["label"].startswith("[QT.THU.01")
    sim = web.post("/api/v1/ask", json=q, headers={"X-API-Key": "khoa-sim"}).json()
    assert not any("QT.THU.01" in c["label"] for c in sim["citations"])
    cid = bv["citations"][0]["chunk_id"]
    assert web.get(f"/api/v1/source/{cid}", headers={"X-API-Key": "khoa-sim"}).status_code == 404
    assert web.get(f"/api/v1/source/{cid}", headers={"X-API-Key": "khoa-bv"}).status_code == 200
    # HIS không tự chọn đơn vị trong gói tin được
    assert (
        web.post("/api/v1/ask", json=q | {"don_vi": "bv"}, headers={"X-API-Key": "khoa-sim"}).status_code
        == 422
    )


# ---------- Excel và PDF ảnh quét (ADR-0008) ----------
TSV_DAU = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext"


def tsv(dong: list[str], conf: float = 92) -> str:
    """Bảng TSV giống đầu ra của Tesseract, để kiểm thử không cần cài Tesseract."""
    out = [TSV_DAU, "1\t1\t0\t0\t0\t0\t0\t0\t10\t10\t-1\t"]
    for i, ln in enumerate(dong, 1):
        out += [f"5\t1\t1\t1\t{i}\t{j}\t0\t0\t1\t1\t{conf}\t{w}" for j, w in enumerate(ln.split(), 1)]
    return "\n".join(out)


def pdf_quet(p, so_trang=1):
    """PDF chỉ có ảnh, không có lớp chữ, như bản chụp từ máy quét."""
    from PIL import Image, ImageDraw

    trang = []
    for i in range(so_trang):
        im = Image.new("RGB", (620, 877), "white")
        ImageDraw.Draw(im).rectangle((60, 80 + 40 * i, 560, 120 + 40 * i), outline="black")
        trang.append(im)
    trang[0].save(p, save_all=True, append_images=trang[1:])
    return p


@pytest.fixture
def quet(monkeypatch):
    """Thay Tesseract bằng bảng chữ cho trước theo từng trang: {số trang: (các dòng, độ tin cậy)}."""
    from src.ingest import ocr

    ocr.xoa_nho()
    trang: dict[int, tuple[list[str], float]] = {}
    monkeypatch.setattr(ocr, "_tesseract", lambda png, c: tsv(*trang[int(png.stem)]))
    yield trang
    ocr.xoa_nho()


def test_ocr_tsv_lines_and_confidence():
    from src.ingest.ocr import dong_tu_tsv

    dong, tc = dong_tu_tsv(tsv(["3.1. Điều dưỡng kiểm kê", "chậm nhất 12 giờ"], 80))
    assert dong == ["3.1. Điều dưỡng kiểm kê", "chậm nhất 12 giờ"] and tc == 80


def test_excel_sheet_and_row_cited(web, tmp_path):
    """TC-TL-02.8"""
    import openpyxl

    wb = openpyxl.Workbook()
    wb.active.title = "Hướng dẫn"
    wb.active.append(["Bảng tra phòng thực hiện dịch vụ mẫu, dùng cho thử nghiệm"])
    ws = wb.create_sheet("Danh mục DVKT")
    ws.append(["Mã dịch vụ", "Tên dịch vụ", "Phòng thực hiện"])
    for i, (ten, phong) in enumerate(
        [("Đo thử chỉ số mẫu A", "Phòng xét nghiệm số 2"), ("Siêu âm thử vùng mẫu B", "Phòng siêu âm số 5")],
        1,
    ):
        ws.append([f"XN.MAU.{i:03}", ten, phong])
    f = tmp_path / "DM.DVKT.01 - Danh muc dich vu mau.xlsx"
    wb.save(f)
    kq = nhap(web, f)
    assert kq[0]["ket_qua"] == "moi", kq
    r = next(x for k, x in ds(web).items() if "DVKT" in k)
    assert duyet(web, r["id"]).status_code == 200
    ap(web)
    a = hoi(web, "Siêu âm thử vùng mẫu B thực hiện ở phòng nào?")
    assert not a["refused"] and "Phòng siêu âm số 5" in a["answer"], a
    assert "Sheet Danh mục DVKT, dòng" in a["citations"][0]["label"]
    old = tmp_path / "cu.xls"
    old.write_bytes(b"\xd0\xcf\x11\xe0 file Excel cu")
    kq = nhap(web, old)[0]
    assert kq["ket_qua"] == "khong_doc" and ".xls hãy lưu lại thành" in kq["ly_do"]


def test_scanned_pdf_read_marked_and_blurry_page_skipped(web, tmp_path, quet):
    """TC-TL-02.9 và trang mờ của TC-TL-02.10"""
    quet[1] = (
        [
            "QUY TRÌNH",
            "Mã số: QT.QUET.01",
            "Ngày ban hành: 05/01/2026",
            "1. MỤC ĐÍCH",
            "1.1. Thống nhất cách bàn giao hồ sơ giấy bản quét.",
            "3. NỘI DUNG THỰC HIỆN",
            "3.1. Điều dưỡng hành chính bàn giao hồ sơ giấy chậm nhất 12 giờ sau khi người bệnh ra về.",
        ],
        91,
    )
    quet[2] = (["chữ nhòe không đọc được"], 31)
    kq = nhap(web, pdf_quet(tmp_path / "QT.QUET.01 - Ban giao ho so.pdf", 2))
    assert kq[0]["ket_qua"] == "moi", kq
    r = ds(web)["QT.QUET.01"]
    assert (
        r["tinh_trang"] == "cho_duyet"
        and "Chữ nhận dạng" in r["ghi_chu"]
        and "Không nạp trang 2" in r["ghi_chu"]
    )
    assert duyet(web, r["id"]).status_code == 200
    ap(web)
    a = hoi(web, "Bàn giao hồ sơ giấy chậm nhất bao lâu sau khi người bệnh ra về?")
    assert (
        not a["refused"] and "12 giờ" in a["answer"] and a["citations"][0]["label"].startswith("[QT.QUET.01")
    )
    assert "nhòe" not in "".join(x["content"] for x in web.get(f"/api/nguon/{r['id']}/xem").json()["doan"])


def test_scanned_pdf_errors_are_explained(web, tmp_path, quet, monkeypatch):
    """TC-TL-02.10: máy chưa cài Tesseract, hoặc mọi trang đều mờ: báo lý do, không nạp."""
    from src.ingest import ocr

    quet[1] = (["mờ"], 20)
    assert "quá mờ" in nhap(web, pdf_quet(tmp_path / "mo.pdf"))[0]["ly_do"]
    monkeypatch.undo()  # trả lại _tesseract thật
    ocr.xoa_nho()
    monkeypatch.setattr(ocr, "cau_hinh", lambda: ocr.load_config()["ocr"] | {"lenh": "khong-co-lenh-nay"})
    kq = nhap(web, pdf_quet(tmp_path / "chua-cai.pdf"))[0]
    assert kq["ket_qua"] == "khong_doc" and "Tesseract" in kq["ly_do"]


def test_scanned_legal_document_needs_checked_dates(web, tmp_path, quet):
    """TC-TL-02.11: văn bản pháp quy bản quét không lấy ngày từ chữ nhận dạng, không duyệt bằng ngày chung."""
    quet[1] = (
        [
            "BỘ Y TẾ",
            "Số: 99/2026/TT-BYT",
            "Hà Nội, ngày 05 tháng 01 năm 2026",
            "THÔNG TƯ",
            "Quy định thử nghiệm mẫu cho kiểm thử phần mềm",
            "Điều 1. Phạm vi điều chỉnh",
            "Thông tư này quy định việc thử nghiệm mẫu.",
            "Điều 2. Hiệu lực thi hành",
            "Thông tư này có hiệu lực từ ngày 01 tháng 02 năm 2026.",
        ],
        90,
    )
    assert nhap(web, pdf_quet(tmp_path / "99_2026_TT-BYT.pdf"))[0]["ket_qua"] == "moi"
    r = ds(web)["99/2026/TT-BYT"]
    assert (
        r["kho"] == "B"
        and not r["ngay_ky"]
        and not r["ngay_hieu_luc"]
        and "người kiểm tra tự ghi" in r["ghi_chu"]
    )
    d = duyet(web, r["id"], tu="2026-01-05")
    assert d.status_code == 422 and "bản quét" in d.json()["detail"]
    s = web.put(
        f"/api/nguon/{r['id']}",
        headers=H,
        json={"du_lieu": {"ngay_ky": "2026-01-05", "ngay_hieu_luc": "2026-02-01"}},
    )
    assert s.status_code == 200, s.text
    assert duyet(web, r["id"]).status_code == 200


@pytest.mark.skipif(
    not shutil.which("tesseract")
    or "vie"
    not in __import__("subprocess").run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout,
    reason="máy chưa cài Tesseract và gói tiếng Việt",
)
def test_real_tesseract_reads_vietnamese(tmp_path):
    """Chạy Tesseract thật trên một trang chữ tiếng Việt có dấu tự vẽ."""
    from PIL import Image, ImageDraw, ImageFont

    from src.ingest import ocr

    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 34)
    im = Image.new("RGB", (1240, 400), "white")
    ImageDraw.Draw(im).text((60, 120), "Điều dưỡng kiểm kê tủ thuốc trực", fill="black", font=font)
    im.save(tmp_path / "that.pdf", resolution=150)
    ocr.xoa_nho()
    kq = ocr.nhan_dang(tmp_path / "that.pdf")
    assert "Điều dưỡng" in " ".join(kq.trang[0]) and kq.tin_cay[0] >= 60
