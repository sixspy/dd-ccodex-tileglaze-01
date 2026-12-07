"""操作员与席位 · tileglaze。"""
from __future__ import annotations

import secrets
import sqlite3
from typing import Any

_TOKENS: dict[str, dict[str, Any]] = {}


def login(conn: sqlite3.Connection, username: str, password: str) -> dict[str, Any]:
    cur = conn.execute(
        "SELECT id, username, role, password, display_name FROM users WHERE username=?",
        (username,),
    )
    row = cur.fetchone()
    if not row or row["password"] != password:
        raise PermissionError("工号或口令错误")
    token = secrets.token_hex(16)
    _TOKENS[token] = {
        "id": row["id"],
        "username": row["username"],
        "role": row["role"],
        "display_name": row["display_name"] or row["username"],
    }
    return {
        "token": token,
        "user": {
            "username": row["username"],
            "role": row["role"],
            "display_name": row["display_name"] or row["username"],
        },
    }


def require(token: str | None, write: bool = False) -> dict[str, Any]:
    if not token or token not in _TOKENS:
        raise PermissionError("未登录")
    user = _TOKENS[token]
    if write and user.get("role") == "viewer":
        raise PermissionError("只读席位禁止写入")
    return user


def logout(token: str | None) -> None:
    if token:
        _TOKENS.pop(token, None)


def list_operators(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    cur = conn.execute(
        "SELECT id, username, role, display_name FROM users ORDER BY username"
    )
    return [dict(r) for r in cur.fetchall()]
