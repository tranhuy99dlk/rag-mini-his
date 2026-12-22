"""CSDL Mini-HIS (SQLite). Schema tự thiết kế cho phòng khám ngoại trú giả lập, tiền tố sim_."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCHEMA = """
CREATE TABLE sim_room(id INTEGER PRIMARY KEY, code TEXT, name TEXT, dept TEXT);
CREATE TABLE sim_user(id INTEGER PRIMARY KEY, code TEXT, display_name TEXT, role TEXT CHECK(role IN('tiep_don','bac_si','thu_ngan','quan_tri')));
CREATE TABLE sim_patient(id INTEGER PRIMARY KEY, code TEXT UNIQUE, full_name TEXT, dob TEXT, sex TEXT, cccd_fake TEXT, phone_fake TEXT, address_fake TEXT, relative_name TEXT);
CREATE TABLE sim_benefit_code(code TEXT PRIMARY KEY, rate INTEGER, description TEXT);
CREATE TABLE sim_insurance_card(id INTEGER PRIMARY KEY, patient_id INTEGER REFERENCES sim_patient, card_no_fake TEXT, benefit_code TEXT REFERENCES sim_benefit_code, valid_from TEXT, valid_to TEXT);
CREATE TABLE sim_icd10(code TEXT PRIMARY KEY, name_vi TEXT, valid_from TEXT, valid_to TEXT);
CREATE TABLE sim_service(id INTEGER PRIMARY KEY, code TEXT UNIQUE, name TEXT, type TEXT CHECK(type IN('kham','xn','cdha','pttt','thu_khac')), bhyt_covered INTEGER, locked INTEGER DEFAULT 0);
CREATE TABLE sim_drug(id INTEGER PRIMARY KEY, code TEXT UNIQUE, name TEXT, unit TEXT, route TEXT, bhyt_covered INTEGER, locked INTEGER DEFAULT 0);
CREATE TABLE sim_price_frame(id INTEGER PRIMARY KEY, item_type TEXT, item_id INTEGER, price INTEGER, valid_from TEXT, valid_to TEXT);
CREATE TABLE sim_order_template(id INTEGER PRIMARY KEY, name TEXT, service_ids TEXT);
CREATE TABLE sim_drug_usage_note(id INTEGER PRIMARY KEY, name TEXT, note TEXT);
CREATE TABLE sim_appointment(id INTEGER PRIMARY KEY, patient_id INTEGER REFERENCES sim_patient, appt_date TEXT, room_id INTEGER REFERENCES sim_room, note TEXT, status TEXT DEFAULT 'da_hen');
CREATE TABLE sim_encounter(id INTEGER PRIMARY KEY, patient_id INTEGER REFERENCES sim_patient, visit_date TEXT, object_type TEXT CHECK(object_type IN('bhyt','dich_vu')), card_id INTEGER REFERENCES sim_insurance_card,
  room_id INTEGER REFERENCES sim_room, queue_no INTEGER, status TEXT DEFAULT 'cho_kham', reason TEXT, pulse INTEGER, temperature REAL, bp TEXT, weight REAL, history TEXT, diagnosis_text TEXT,
  disposition TEXT, locked INTEGER DEFAULT 0);
CREATE TABLE sim_diagnosis(id INTEGER PRIMARY KEY, encounter_id INTEGER REFERENCES sim_encounter, icd_code TEXT, is_primary INTEGER);
CREATE TABLE sim_service_order(id INTEGER PRIMARY KEY, encounter_id INTEGER REFERENCES sim_encounter, service_id INTEGER REFERENCES sim_service, qty INTEGER DEFAULT 1, unit_price INTEGER, bhyt_pay INTEGER, status TEXT DEFAULT 'chua_thu', receipt_id INTEGER);
CREATE TABLE sim_prescription_item(id INTEGER PRIMARY KEY, encounter_id INTEGER REFERENCES sim_encounter, rx_type TEXT CHECK(rx_type IN('tai_quay','mua_ngoai')), drug_id INTEGER REFERENCES sim_drug, dose TEXT, times_per_day INTEGER,
  days INTEGER, qty INTEGER, usage_note TEXT, long_term INTEGER DEFAULT 0, charge INTEGER, unit_price INTEGER, bhyt_pay INTEGER, status TEXT DEFAULT 'chua_thu', receipt_id INTEGER);
CREATE TABLE sim_referral(encounter_id INTEGER PRIMARY KEY REFERENCES sim_encounter, to_facility TEXT, reason TEXT);
CREATE TABLE sim_sick_leave(encounter_id INTEGER PRIMARY KEY REFERENCES sim_encounter, days INTEGER, from_date TEXT, workplace TEXT);
CREATE TABLE sim_receipt(id INTEGER PRIMARY KEY, encounter_id INTEGER REFERENCES sim_encounter, type TEXT CHECK(type IN('thu','tam_ung')), amount INTEGER, cashier TEXT, created_at TEXT, cancelled INTEGER DEFAULT 0);
CREATE TABLE sim_rule(code TEXT PRIMARY KEY, description TEXT, fix TEXT, screen TEXT, enabled INTEGER DEFAULT 1, source_ref TEXT, source_anchor TEXT);
CREATE TABLE sim_support_ticket(id INTEGER PRIMARY KEY, created_at TEXT, screen_code TEXT, category TEXT, content TEXT, asked_assistant INTEGER, participant TEXT, status TEXT DEFAULT 'moi');
CREATE TABLE sim_task_event(id INTEGER PRIMARY KEY, participant TEXT, task_code TEXT, condition TEXT, event TEXT, ts TEXT, detail TEXT);
CREATE TABLE sim_survey(id INTEGER PRIMARY KEY, participant TEXT, kind TEXT, answers TEXT, created_at TEXT);
CREATE TABLE sim_audit_log(id INTEGER PRIMARY KEY, ts TEXT, actor TEXT, action TEXT, entity TEXT);
"""


def db_path() -> Path:
    return Path(os.environ.get("MINIHIS_DB") or ROOT / "data/runtime/minihis.sqlite")


def connect() -> sqlite3.Connection:
    p = db_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(p, timeout=15)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
