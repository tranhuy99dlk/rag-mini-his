"""Trợ lý chạy riêng, HIS gọi qua API v1 (CN-TH-01, CN-TH-02; ho-so/09_API.md)."""

import ast
import json
import os
import shutil
import subprocess
import sys

import pytest

from src.common.config import ROOT

Q = {"question": "Bảng kê báo BK-03 xử lý thế nào?"}
SIM = {"X-API-Key": "khoa-sim"}


def test_v1_needs_key(api):
    """TC-TH-01.1"""
    for h in ({}, {"X-API-Key": "sai"}, {"X-API-Key": ""}):
        assert api.post("/api/v1/ask", json=Q, headers=h).status_code == 401
        assert api.get("/api/v1/health", headers=h).status_code == 401
        assert api.get("/api/v1/source/A:x", headers=h).status_code == 401
        assert (
            api.post("/api/v1/feedback", json={"log_id": "x", "rating": "sai"}, headers=h).status_code == 401
        )
    r = api.post("/api/v1/ask", json=Q, headers=SIM)
    assert r.status_code == 200 and r.json()["citations"] and r.json()["kb_version"]
    c = r.json()["citations"][0]
    assert api.get("/api/v1/source/" + c["chunk_id"], headers=SIM).json()["content"]
    assert api.post(
        "/api/v1/feedback", json={"log_id": r.json()["log_id"], "rating": "huu_ich"}, headers=SIM
    ).json()
    assert api.get("/api/v1/health", headers=SIM).json()["don_vi"] == "sim"


def test_src_never_imports_minihis():
    """YC-TH-01.1, kiểm tra tĩnh: không file nào trong src/ import minihis."""
    for f in (ROOT / "src").rglob("*.py"):
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            names = (
                [a.name for a in n.names]
                if isinstance(n, ast.Import)
                else [n.module or ""]
                if isinstance(n, ast.ImportFrom)
                else []
            )
            assert not any(x.split(".")[0] == "minihis" for x in names), f


def test_assistant_runs_without_minihis(tmp_path):
    """TC-TH-01.2: chép trợ lý sang thư mục không có minihis/, vẫn chạy và trả lời được."""
    bo = shutil.ignore_patterns("__pycache__")
    for d in ("src", "app", "data/processed/sim", "data/registry"):
        shutil.copytree(ROOT / d, tmp_path / d, ignore=bo)
    shutil.copy(ROOT / "config.yaml", tmp_path / "config.yaml")
    code = """
import json, sys
from fastapi.testclient import TestClient
from src.api.main import create_app
from src.api.store import Store
from src.common.config import load_config
with TestClient(create_app(load_config("demo"), store=Store(sys.argv[1]), khoa_api={"k": "sim"})) as c:
    r = c.post("/api/v1/ask", json={"question": "Bảng kê báo BK-03 xử lý thế nào?"}, headers={"X-API-Key": "k"})
print(json.dumps({"status": r.status_code, "cites": len(r.json()["citations"]),
                  "minihis": [m for m in sys.modules if m.split(".")[0] == "minihis"]}))
"""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "KHO_DIR", "MINIHIS_DB")}
    p = subprocess.run(
        [sys.executable, "-c", code, str(tmp_path / "log.sqlite")],
        cwd=tmp_path,
        env=env | {"PYTHONPATH": str(tmp_path), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"},
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert p.returncode == 0, p.stderr[-2000:]
    assert not (tmp_path / "minihis").exists()
    kq = json.loads(p.stdout.strip().splitlines()[-1])
    assert kq["status"] == 200 and kq["cites"] >= 1 and kq["minihis"] == []


@pytest.mark.parametrize(
    "body",
    [
        Q | {"ho_ten": "Nguyễn Văn A"},
        Q | {"context": {"ho_ten": "Nguyễn Văn A"}},
        Q | {"context": {"record": {"ref": "a91f", "ho_ten": "Nguyễn Văn A"}}},
        Q
        | {
            "context": {
                "record": {
                    "ref": "a91f",
                    "forms": [{"form": "NT-01", "need": 1, "signed": 0, "nguoi_ky": "X"}],
                }
            }
        },
        Q | {"context": {"role": "Nguyễn Văn A"}},
        Q | {"context": {"record": {"ref": "Nguyễn Văn A"}}},
        Q | {"context": {"record": {"ref": "a91f", "forms": [{"form": "NT-01", "need": 1, "signed": 2}]}}},
    ],
)
def test_unknown_fields_rejected(api, body):
    """TC-TH-02.2: trường ngoài danh sách, hoặc chữ tự do trong trường mã, bị từ chối 422."""
    assert api.post("/api/v1/ask", json=body, headers=SIM).status_code == 422


def test_record_summary_counted_by_program(api):
    """TC-TH-02.3: hồ sơ cần 6 chữ ký, đã có 5. Con số do chương trình cộng, không do LLM."""
    forms = [{"form": f"NT-0{i}", "need": 1, "signed": 1} for i in range(1, 5)]
    forms.append(
        {
            "form": "NT-08",
            "need": 2,
            "signed": 1,
            "submitted_by_role": "bac_si",
            "next_role": "dai_dien_don_vi",
        }
    )
    ctx = {
        "screen": "SIM-BA-02",
        "role": "bac_si",
        "record": {
            "ref": "a91f",
            "status": "cho_du_chu_ky",
            "forms": forms,
            "xml_errors": [{"code": "XM-07"}],
        },
    }
    s = api.post("/api/v1/ask", json=Q | {"context": ctx}, headers=SIM).json()["record_summary"]
    assert s == {
        "forms_done": 4,
        "forms_total": 5,
        "signed": 5,
        "need": 6,
        "waiting": [{"form": "NT-08", "next_role": "dai_dien_don_vi"}],
        "xml_errors": ["XM-07"],
    }
    assert api.post("/api/v1/ask", json=Q, headers=SIM).json()["record_summary"] is None


class Ghi:
    """Bọc client của trợ lý, ghi lại mọi gói tin Mini-HIS gửi đi."""

    def __init__(self, c):
        self.c, self.goi = c, []

    def request(self, method, url, **kw):
        self.goi.append((method, url, kw.get("headers", {}), kw.get("json")))
        return self.c.request(method, url, **kw)


def test_his_sends_no_identity(api, tmp_path, monkeypatch):
    """YC-TH-02.2: Mini-HIS chỉ gửi mã màn hình, tên màn hình, vai trò; khóa không xuống trình duyệt."""
    from conftest import mini_his

    from minihis.ket_noi import KetNoi

    g = Ghi(api)
    with mini_his(KetNoi("http://testserver", "khoa-sim", client=g), tmp_path, monkeypatch) as his:
        trang = his.get("/his/bang-ke").text
        d = his.post("/api/ask", json=Q | {"screen_code": "SIM-VP-02"}).json()
        assert his.get("/api/source/" + d["citations"][0]["chunk_id"]).json()["content"]
        assert his.post("/api/feedback", json={"log_id": d["log_id"], "rating": "huu_ich"}).json() == {
            "ok": True
        }
    assert "khoa-sim" not in trang and "X-API-Key" not in trang
    m, url, h, body = g.goi[0]
    assert (m, url, h) == ("POST", "http://testserver/api/v1/ask", {"X-API-Key": "khoa-sim"})
    assert body == {
        "question": Q["question"],
        "context": {"screen": "SIM-VP-02", "screen_path": "Viện phí > Kiểm tra bảng kê", "role": "bac_si"},
    }
