from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path

from ..history import ThesisDelta, classify_delta
from ..models import CompanyEvaluation


SCHEMA = """
CREATE TABLE IF NOT EXISTS evaluations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticker TEXT NOT NULL,
  decision TEXT NOT NULL,
  decision_reason TEXT NOT NULL,
  drift_score REAL,
  payload_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS escalations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticker TEXT NOT NULL,
  reason TEXT NOT NULL,
  severity TEXT NOT NULL,
  conflict_count INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT "OPEN",
  reviewed_by TEXT,
  reviewed_note TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS thesis_versions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticker TEXT NOT NULL,
  thesis_version INTEGER NOT NULL,
  state_primary TEXT NOT NULL,
  state_secondary TEXT NOT NULL,
  change_reason TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(ticker, thesis_version)
);
"""


class SQLiteAuditStore:
    def __init__(self, db_path: str = "data/snappos_engine.db") -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def save_evaluation(self, evaluation: CompanyEvaluation) -> int:
        payload = asdict(evaluation)
        payload["decision"] = evaluation.decision.value if evaluation.decision else None
        drift_score = evaluation.drift.drift_score if evaluation.drift else None
        cur = self.conn.execute(
            """
            INSERT INTO evaluations (ticker, decision, decision_reason, drift_score, payload_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                evaluation.company.ticker,
                payload["decision"] or "UNKNOWN",
                evaluation.decision_reason,
                drift_score,
                json.dumps(payload, ensure_ascii=False),
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)


    def save_escalation(self, ticker: str, reason: str, severity: str, conflict_count: int) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO escalations (ticker, reason, severity, conflict_count, status)
            VALUES (?, ?, ?, ?, "OPEN")
            """,
            (ticker, reason, severity, conflict_count),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def save_thesis_version(self, ticker: str, state_primary: str, state_secondary: str, change_reason: str) -> int:
        cur = self.conn.execute("SELECT COALESCE(MAX(thesis_version), 0) FROM thesis_versions WHERE ticker = ?", (ticker,))
        version = int(cur.fetchone()[0]) + 1
        self.conn.execute(
            """
            INSERT INTO thesis_versions (ticker, thesis_version, state_primary, state_secondary, change_reason)
            VALUES (?, ?, ?, ?, ?)
            """,
            (ticker, version, state_primary, state_secondary, change_reason),
        )
        self.conn.commit()
        return version

    def list_recent(self, ticker: str, limit: int = 5) -> list[dict]:
        cur = self.conn.execute(
            """
            SELECT ticker, decision, decision_reason, drift_score, created_at
            FROM evaluations
            WHERE ticker = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (ticker, limit),
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


    def get_thesis_version(self, ticker: str, thesis_version: int) -> dict | None:
        cur = self.conn.execute(
            """
            SELECT ticker, thesis_version, state_primary, state_secondary, change_reason
            FROM thesis_versions
            WHERE ticker = ? AND thesis_version = ?
            """,
            (ticker, thesis_version),
        )
        row = cur.fetchone()
        if not row:
            return None
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))

    def diff_thesis_versions(self, ticker: str, version_a: int, version_b: int) -> ThesisDelta:
        va = self.get_thesis_version(ticker, version_a)
        vb = self.get_thesis_version(ticker, version_b)
        if va is None or vb is None:
            raise ValueError(f"Missing thesis version for ticker={ticker}, a={version_a}, b={version_b}")

        delta = classify_delta(
            from_primary=va["state_primary"],
            to_primary=vb["state_primary"],
            from_secondary=va["state_secondary"],
            to_secondary=vb["state_secondary"],
        )
        return ThesisDelta(
            ticker=ticker,
            from_version=version_a,
            to_version=version_b,
            from_primary=va["state_primary"],
            to_primary=vb["state_primary"],
            from_secondary=va["state_secondary"],
            to_secondary=vb["state_secondary"],
            reason_from=va["change_reason"],
            reason_to=vb["change_reason"],
            delta_classification=delta,
        )


    def list_open_escalations(self, limit: int = 50) -> list[dict]:
        cur = self.conn.execute(
            """
            SELECT id, ticker, reason, severity, conflict_count, status, created_at
            FROM escalations
            WHERE status = 'OPEN'
            ORDER BY id ASC
            LIMIT ?
            """,
            (limit,),
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]

    def resolve_escalation(self, escalation_id: int, reviewed_by: str, reviewed_note: str) -> bool:
        cur = self.conn.execute(
            """
            UPDATE escalations
            SET status = 'RESOLVED', reviewed_by = ?, reviewed_note = ?
            WHERE id = ? AND status = 'OPEN'
            """,
            (reviewed_by, reviewed_note, escalation_id),
        )
        self.conn.commit()
        return cur.rowcount > 0
