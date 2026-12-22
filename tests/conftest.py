import json

import pytest

from src.common.config import ROOT, load_config
from src.generation.assistant import Assistant

ROWS = ROOT / "data/processed/sim/chunks.jsonl"


@pytest.fixture(scope="session")
def cfg():
    return load_config("demo")


@pytest.fixture(scope="session")
def chunks():
    if not ROWS.exists():
        pytest.skip("chưa có dữ liệu, chạy: make build")
    return [json.loads(x) for x in ROWS.read_text(encoding="utf-8").splitlines()]


@pytest.fixture(scope="session")
def bot(cfg, chunks):
    return Assistant(cfg)


KHOA = {"khoa-sim": "sim", "khoa-bv": "bv"}


@pytest.fixture()
def api(cfg, bot, tmp_path):
    """Trợ lý chạy riêng (cổng 8001 khi chạy thật). Hai khóa thử: Mini-HIS (sim) và một HIS khác (bv)."""
    from fastapi.testclient import TestClient

    from src.api.main import create_app
    from src.api.store import Store

    with TestClient(create_app(cfg, bot, Store(tmp_path / "log.sqlite"), KHOA)) as c:
        yield c


def mini_his(tro_ly, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    monkeypatch.setenv("MINIHIS_DB", str(tmp_path / "his.sqlite"))
    from minihis.main import create_app

    return TestClient(create_app(tro_ly))


@pytest.fixture()
def client(api, tmp_path, monkeypatch):
    """Mini-HIS (cổng 8000) gọi trợ lý qua API v1. Trợ lý chạy trong cùng tiến trình, không mở mạng."""
    from minihis.ket_noi import KetNoi

    with mini_his(KetNoi("http://testserver", "khoa-sim", client=api), tmp_path, monkeypatch) as c:
        yield c


@pytest.fixture()
def his_mot_minh(tmp_path, monkeypatch):
    """Mini-HIS trỏ tới một cổng không có trợ lý nào nghe."""
    from minihis.ket_noi import KetNoi

    with mini_his(KetNoi("http://127.0.0.1:9", "khoa-sim", timeout=2), tmp_path, monkeypatch) as c:
        yield c
