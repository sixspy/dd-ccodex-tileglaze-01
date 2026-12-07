"""回收釉与淋釉克重同笔对齐。"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from typing import Any


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def list_reclaim(conn: sqlite3.Connection, q: str | None = None) -> list[dict[str, Any]]:
    sql = "SELECT * FROM reclaim_batches WHERE 1=1"
    params: list[Any] = []
    if q:
        sql += " AND (batch_no LIKE ? OR pail_no LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like])
    sql += " ORDER BY id DESC LIMIT 200"
    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()]


def align_wet_reclaim(
    conn: sqlite3.Connection, run_id: int, wet_g: float, reclaim_g: float
) -> dict[str, Any]:
    conn.execute(
        "INSERT INTO align_pairs(run_id, wet_g, reclaim_g, aligned, written_at) VALUES (?,?,?,1,?)",
        (run_id, wet_g, reclaim_g, _now()),
    )
    conn.execute(
        "UPDATE glaze_runs SET wet_g=?, reclaim_g=?, updated_at=? WHERE id=?",
        (wet_g, reclaim_g, _now(), run_id),
    )
    conn.commit()
    cur = conn.execute(
        "SELECT * FROM align_pairs WHERE run_id=? ORDER BY id DESC LIMIT 1", (run_id,)
    )
    return dict(cur.fetchone())


def open_batch(conn: sqlite3.Connection, batch_no: str, run_id: int, pail_no: str, line_code: str) -> dict[str, Any]:
    conn.execute(
        """INSERT INTO reclaim_batches(batch_no, run_id, pail_no, line_code, status)
        VALUES (?,?,?,?,'open')""",
        (batch_no, run_id, pail_no, line_code),
    )
    conn.commit()
    cur = conn.execute("SELECT * FROM reclaim_batches WHERE batch_no=?", (batch_no,))
    return dict(cur.fetchone())

def reclaim_hint_0(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #0，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 0, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def align_hint_1(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #1，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 1, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def pail_hint_2(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #2，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 2, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def wet_hint_3(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #3，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 3, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def reclaim_hint_4(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #4，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 4, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def align_hint_5(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #5，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 5, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def pail_hint_6(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #6，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 6, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def wet_hint_7(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #7，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 7, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def reclaim_hint_8(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #8，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 8, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def align_hint_9(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #9，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 9, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def pail_hint_10(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #10，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 10, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def wet_hint_11(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #11，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 11, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def reclaim_hint_12(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #12，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 12, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def align_hint_13(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #13，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 13, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def pail_hint_14(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #14，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 14, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def wet_hint_15(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #15，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 15, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def reclaim_hint_16(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #16，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 16, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def align_hint_17(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #17，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 17, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def pail_hint_18(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #18，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 18, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def wet_hint_19(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #19，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 19, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def reclaim_hint_20(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #20，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 20, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def align_hint_21(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """reclaim 领域提示 #21，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "reclaim", "hint": 21, "ctx_keys": list(base.keys()), "domain": "tileglaze"}
