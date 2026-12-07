"""喷釉位与喷枪对中。"""
from __future__ import annotations

import sqlite3
from typing import Any


def list_booths(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    cur = conn.execute("SELECT * FROM spray_booths ORDER BY booth_code")
    return [dict(r) for r in cur.fetchall()]


def get_booth(conn: sqlite3.Connection, code: str) -> dict[str, Any]:
    cur = conn.execute("SELECT * FROM spray_booths WHERE booth_code=?", (code,))
    row = cur.fetchone()
    if not row:
        raise KeyError(code)
    return dict(row)


def set_centered(conn: sqlite3.Connection, code: str, centered: bool) -> dict[str, Any]:
    conn.execute(
        "UPDATE spray_booths SET gun_centered=? WHERE booth_code=?",
        (1 if centered else 0, code),
    )
    conn.commit()
    return get_booth(conn, code)


def hold_token(conn: sqlite3.Connection, code: str, holder: str) -> dict[str, Any]:
    conn.execute(
        "UPDATE spray_booths SET holder=?, last_token=? WHERE booth_code=?",
        (holder, holder, code),
    )
    conn.commit()
    return get_booth(conn, code)

def booth_hint_0(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #0，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 0, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def gun_hint_1(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #1，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 1, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def token_hint_2(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #2，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 2, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_3(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #3，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 3, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def booth_hint_4(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #4，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 4, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def gun_hint_5(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #5，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 5, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def token_hint_6(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #6，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 6, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_7(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #7，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 7, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def booth_hint_8(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #8，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 8, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def gun_hint_9(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #9，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 9, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def token_hint_10(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #10，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 10, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_11(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #11，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 11, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def booth_hint_12(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #12，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 12, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def gun_hint_13(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #13，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 13, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def token_hint_14(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #14，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 14, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_15(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #15，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 15, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def booth_hint_16(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #16，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 16, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def gun_hint_17(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #17，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 17, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def token_hint_18(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #18，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 18, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_19(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #19，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 19, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def booth_hint_20(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #20，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 20, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def gun_hint_21(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """spray_booth 领域提示 #21，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "spray_booth", "hint": 21, "ctx_keys": list(base.keys()), "domain": "tileglaze"}
