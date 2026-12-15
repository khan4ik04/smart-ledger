"""A session-only ledger populated with the bundled fictional transactions."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import streamlit as st

from app import db
from app.importer import categorizer, loader

_SAMPLE_DIR = Path(__file__).resolve().parents[2] / "data"
BUDGET_MONTH = "2026-11"
_SAMPLE_BUDGETS = {"교육": 22_500, "카페": 15_000, "쇼핑": 30_000}


def open_demo() -> sqlite3.Connection:
    """Return a new sample ledger that disappears when the session ends."""
    rules = categorizer.load_rules()
    conn = db.connect(":memory:", check_same_thread=False)
    try:
        for filename in ("sample_transactions.csv", "sample_bank.csv"):
            sample = loader.load_file(_SAMPLE_DIR / filename)
            db.add_transactions(conn, categorizer.categorize_frame(sample, rules))
        for category, amount in _SAMPLE_BUDGETS.items():
            db.set_budget(conn, category, BUDGET_MONTH, amount)
    except Exception:
        conn.close()
        raise
    return conn


def start() -> None:
    if "demo_connection" not in st.session_state:
        st.session_state["demo_connection"] = open_demo()
    st.session_state["ledger_page"] = "대시보드"


def stop() -> None:
    st.session_state.pop("demo_connection").close()
    st.session_state["ledger_page"] = "대시보드"
