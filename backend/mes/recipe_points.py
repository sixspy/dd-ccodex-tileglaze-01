"""窑车釉方点位与结批封印。"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from typing import Any

from backend.mes import kiln_cars


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def list_for_car(conn: sqlite3.Connection, car_no: str) -> list[dict[str, Any]]:
    car = kiln_cars.get_car(conn, car_no)
    cur = conn.execute(
        "SELECT * FROM recipe_points WHERE car_id=? ORDER BY id", (car["id"],)
    )
    return [dict(r) for r in cur.fetchall()]


def add_point(
    conn: sqlite3.Connection,
    car_no: str,
    glaze_pt: str,
    line_code: str,
) -> dict[str, Any]:
    car = kiln_cars.get_car(conn, car_no)
    conn.execute(
        """INSERT INTO recipe_points(car_id, glaze_pt, line_code, sealed)
        VALUES (?,?,?,0)""",
        (car["id"], glaze_pt, line_code),
    )
    conn.commit()
    pts = list_for_car(conn, car_no)
    return pts[-1]


def seal_car_recipe(conn: sqlite3.Connection, car_no: str) -> list[dict[str, Any]]:
    car = kiln_cars.get_car(conn, car_no)
    conn.execute(
        "UPDATE recipe_points SET sealed=1 WHERE car_id=? AND sealed=0",
        (car["id"],),
    )
    conn.commit()
    return list_for_car(conn, car_no)


def describe_points(conn: sqlite3.Connection, car_no: str) -> dict[str, Any]:
    pts = list_for_car(conn, car_no)
    sealed = sum(1 for p in pts if p.get("sealed"))
    return {
        "car_no": car_no,
        "points": pts,
        "total": len(pts),
        "sealed_count": sealed,
        "open_count": len(pts) - sealed,
        "at": _now(),
    }


def cross_line_mismatch(conn: sqlite3.Connection, pail_no: str, expected_line: str) -> dict[str, Any]:
    """釉桶挂线校验（只读诊断，空桩 pail_line 题面补齐写闸）。"""
    cur = conn.execute(
        "SELECT * FROM reclaim_batches WHERE pail_no=?", (pail_no,)
    )
    row = cur.fetchone()
    if not row:
        return {"pail_no": pail_no, "found": False}
    actual = row["line_code"] or ""
    return {
        "pail_no": pail_no,
        "found": True,
        "expected_line": expected_line,
        "actual_line": actual,
        "mismatch": actual != expected_line,
    }