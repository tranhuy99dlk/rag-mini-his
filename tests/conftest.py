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


@pytest.fixture()
def client(cfg, bot, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    monkeypatch.setenv("MINIHIS_DB", str(tmp_path / "his.sqlite"))
    from src.api.main import create_app
    from src.api.store import Store

    with TestClient(create_app(cfg, bot, Store(tmp_path / "log.sqlite"))) as c:
        yield c
