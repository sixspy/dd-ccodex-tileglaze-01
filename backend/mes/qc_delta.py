"""色差样与窑后双戳。"""
from __future__ import annotations

import sqlite3
from typing import Any


def list_samples(conn: sqlite3.Connection, run_id: int | None = None) -> list[dict[str, Any]]:
    if run_id:
        cur = conn.execute(
            "SELECT * FROM delta_e_samples WHERE run_id=? ORDER BY id DESC", (run_id,)
        )
    else:
        cur = conn.execute("SELECT * FROM delta_e_samples ORDER BY id DESC LIMIT 100")
    return [dict(r) for r in cur.fetchall()]


def register_sample(conn: sqlite3.Connection, sample_no: str, run_id: int, de: float) -> dict[str, Any]:
    conn.execute(
        """INSERT INTO delta_e_samples(sample_no, run_id, de_value, returned, prefill_blocked)
        VALUES (?,?,?,0,1)""",
        (sample_no, run_id, de),
    )
    conn.commit()
    cur = conn.execute("SELECT * FROM delta_e_samples WHERE sample_no=?", (sample_no,))
    return dict(cur.fetchone())


def mark_returned(conn: sqlite3.Connection, sample_no: str) -> dict[str, Any]:
    conn.execute(
        "UPDATE delta_e_samples SET returned=1, prefill_blocked=0 WHERE sample_no=?",
        (sample_no,),
    )
    conn.commit()
    cur = conn.execute("SELECT * FROM delta_e_samples WHERE sample_no=?", (sample_no,))
    return dict(cur.fetchone())


def stamp_row(conn: sqlite3.Connection, run_id: int, viscosity_ok: bool, delta_ok: bool) -> dict[str, Any]:
    conn.execute(
        """INSERT INTO stamp_rows(run_id, viscosity_ok, delta_ok, stamped)
        VALUES (?,?,?,?)""",
        (run_id, 1 if viscosity_ok else 0, 1 if delta_ok else 0, 1 if viscosity_ok and delta_ok else 0),
    )
    conn.commit()
    cur = conn.execute(
        "SELECT * FROM stamp_rows WHERE run_id=? ORDER BY id DESC LIMIT 1", (run_id,)
    )
    return dict(cur.fetchone())

def delta_hint_0(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #0，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 0, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def sample_hint_1(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #1，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 1, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def stamp_hint_2(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #2，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 2, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def color_hint_3(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #3，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 3, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def delta_hint_4(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #4，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 4, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def sample_hint_5(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #5，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 5, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def stamp_hint_6(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #6，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 6, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def color_hint_7(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #7，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 7, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def delta_hint_8(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #8，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 8, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def sample_hint_9(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #9，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 9, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def stamp_hint_10(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #10，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 10, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def color_hint_11(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #11，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 11, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def delta_hint_12(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #12，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 12, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def sample_hint_13(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #13，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 13, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def stamp_hint_14(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #14，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 14, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def color_hint_15(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #15，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 15, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def delta_hint_16(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #16，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 16, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def sample_hint_17(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #17，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 17, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def stamp_hint_18(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #18，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 18, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def color_hint_19(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #19，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 19, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def delta_hint_20(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #20，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 20, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def sample_hint_21(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #21，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 21, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def stamp_hint_22(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #22，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 22, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def color_hint_23(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """qc_delta 领域提示 #23，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "qc_delta", "hint": 23, "ctx_keys": list(base.keys()), "domain": "tileglaze"}
