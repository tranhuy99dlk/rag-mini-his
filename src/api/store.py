"""Nhật ký hỏi đáp và phản hồi (SQLite). Không lưu danh tính; câu hỏi chỉ lưu bản đã che PII."""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

from src.common.config import ROOT

DDL = """
CREATE TABLE IF NOT EXISTS qa_log(log_id TEXT PRIMARY KEY, created_at TEXT, session_id TEXT, dept_code TEXT, screen_code TEXT, query_scrubbed TEXT, pii_detected INTEGER, route TEXT, as_of_date TEXT,
 retrieved TEXT, citations TEXT, answer TEXT, refused INTEGER, refuse_reason TEXT, latency_ms INTEGER, config_version TEXT, kb_version TEXT, model TEXT);
CREATE TABLE IF NOT EXISTS feedback(log_id TEXT PRIMARY KEY REFERENCES qa_log ON DELETE CASCADE, rating TEXT CHECK(rating IN('huu_ich','khong_huu_ich','sai')), created_at TEXT);
"""


class Store:
    def __init__(self, path: Path | None = None):
        self.path = Path(path or os.environ.get("TROLY_LOG_DB") or ROOT / "data/runtime/log.sqlite")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._c()) as c:
            c.executescript(DDL)

    def _c(self) -> sqlite3.Connection:
        c = sqlite3.connect(self.path, timeout=15)
        c.execute("PRAGMA foreign_keys=ON")
        return c

    def add(self, r: dict, session: str, dept: str, screen: str, versions: tuple[str, str, str]) -> str:
        lid = uuid.uuid4().hex
        with closing(self._c()) as c:
            c.execute(
                f"INSERT INTO qa_log VALUES({','.join('?' * 18)})",
                (
                    lid,
                    datetime.now().isoformat(timespec="seconds"),
                    session,
                    dept,
                    screen,
                    r["question"],
                    int(bool(r["pii"])),
                    r["route"],
                    r["as_of_date"],
                    json.dumps(r["retrieved"], ensure_ascii=False),
                    json.dumps([x["label"] for x in r["citations"]], ensure_ascii=False),
                    r["answer"],
                    int(r["refused"]),
                    r["refuse_reason"],
                    r["latency_ms"],
                    *versions,
                ),
            )
            c.commit()
        return lid

    def feedback(self, log_id: str, rating: str) -> bool:
        with closing(self._c()) as c:
            try:
                c.execute(
                    "INSERT OR REPLACE INTO feedback VALUES(?,?,?)",
                    (log_id, rating, datetime.now().isoformat(timespec="seconds")),
                )
                c.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def purge(self, days: int) -> int:
        with closing(self._c()) as c:
            n = c.execute(
                "DELETE FROM qa_log WHERE created_at<?",
                ((datetime.now() - timedelta(days=days)).isoformat(),),
            ).rowcount
            c.commit()
            return n
