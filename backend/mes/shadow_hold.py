"""错釉影子扣留只读册（题面「整车退回或影子扣留择一」参照）。"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def list_bins(conn: sqlite3.Connection, kind: str | None = None) -> list[dict[str, Any]]:
    if kind:
        cur = conn.execute(
            "SELECT * FROM shadow_bins WHERE kind=? ORDER BY id DESC", (kind,)
        )
    else:
        cur = conn.execute("SELECT * FROM shadow_bins ORDER BY id DESC LIMIT 100")
    out = []
    for row in cur.fetchall():
        item = dict(row)
        try:
            item["payload_obj"] = json.loads(row["payload"] or "{}")
        except json.JSONDecodeError:
            item["payload_obj"] = {}
        out.append(item)
    return out


def describe_mis_glaze(conn: sqlite3.Connection, run_no: str) -> dict[str, Any]:
    cur = conn.execute("SELECT id FROM glaze_runs WHERE run_no=?", (run_no,))
    run = cur.fetchone()
    if not run:
        return {"run_no": run_no, "found": False}
    bins = conn.execute(
        "SELECT * FROM shadow_bins WHERE kind='mis_glaze' AND payload LIKE ?",
        (f"%{run_no}%",),
    ).fetchall()
    return {
        "run_no": run_no,
        "found": True,
        "shadow_count": len(bins),
        "items": [dict(b) for b in bins],
        "note": "正式退回或影子扣留写路径在 mis_glaze 空桩择一",
    }


def seed_demo_bin(conn: sqlite3.Connection, run_no: str) -> dict[str, Any]:
    payload = json.dumps({"run_no": run_no, "reason": "demo_shadow", "at": _now()})
    conn.execute(
        "INSERT INTO shadow_bins(kind, payload, promoted) VALUES (?,?,0)",
        ("mis_glaze", payload),
    )
    conn.commit()
    return list_bins(conn, "mis_glaze")[0]