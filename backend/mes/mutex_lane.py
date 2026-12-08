"""装车/喷釉位争用痕（只读列出 + 原子互斥占车位）。"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from typing import Any

from backend.bootstrap.db import write_connect


class BoothBusyError(Exception):
    """喷釉位已被他人持扳手占用（互斥冲突）。"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def booth_lock_name(booth: str) -> str:
    return f"booth:{booth}"


def claim_booth(
    conn: sqlite3.Connection, booth: str, operator: str
) -> dict[str, Any]:
    """互斥占用喷釉位。

    单事务内以条件 UPDATE（holder 为空才允许写入）做原子抢占：
    并发双请求下数据库行锁保证恰一笔成功，失败者 rowcount=0，
    记一条 mutex_marks（winner/loser）并抛 BoothBusyError，绝不双占。
    """
    lock_name = booth_lock_name(booth)
    # 写事务走线程局部独立连接，并发对打由 SQLite 文件锁仲裁，
    # 不在请求共享连接上嵌套事务
    w = write_connect()
    w.execute("BEGIN IMMEDIATE")
    try:
        cur = w.execute(
            "UPDATE spray_booths SET holder=?, last_token=? "
            "WHERE booth_code=? AND (holder IS NULL OR holder='')",
            (operator, operator, booth),
        )
        if cur.rowcount == 0:
            winner_row = w.execute(
                "SELECT holder FROM spray_booths WHERE booth_code=?", (booth,)
            ).fetchone()
            winner = winner_row["holder"] if winner_row else "unknown"
            w.execute(
                "INSERT INTO mutex_marks(lock_name, winner, loser, created_at) VALUES (?,?,?,?)",
                (lock_name, winner, operator, _now()),
            )
            w.commit()
            raise BoothBusyError(
                f"喷釉位{booth}已被 {winner} 占用，{operator} 互斥拒绝"
            )
        w.commit()
    except BoothBusyError:
        raise
    except Exception:
        w.rollback()
        raise

    return {
        "ok": True,
        "booth": booth,
        "holder": operator,
        "lock": lock_name,
    }


def release_booth(
    conn: sqlite3.Connection, booth: str, operator: str
) -> dict[str, Any]:
    """释放喷釉位；仅当前持扳手者可释放。"""
    row = conn.execute(
        "SELECT holder FROM spray_booths WHERE booth_code=?", (booth,)
    ).fetchone()
    if row is None:
        raise KeyError(booth)
    if row["holder"] != operator:
        raise BoothBusyError(
            f"{operator} 非持扳手者（当前 {row['holder']}），无权释放 {booth}"
        )
    w = write_connect()
    w.execute("BEGIN IMMEDIATE")
    try:
        w.execute(
            "UPDATE spray_booths SET holder='', last_token=NULL WHERE booth_code=?",
            (booth,),
        )
        w.commit()
    except Exception:
        w.rollback()
        raise
    return {"ok": True, "booth": booth, "holder": ""}


def record_race(
    conn: sqlite3.Connection, lock_name: str, winner: str, loser: str
) -> dict[str, Any]:
    conn.execute(
        """INSERT INTO mutex_marks(lock_name, winner, loser, created_at)
        VALUES (?,?,?,?)""",
        (lock_name, winner, loser, _now()),
    )
    conn.commit()
    return {"lock": lock_name, "winner": winner, "loser": loser, "recorded": True}


def recent(conn: sqlite3.Connection, limit: int = 50) -> list[dict[str, Any]]:
    cur = conn.execute(
        "SELECT * FROM mutex_marks ORDER BY id DESC LIMIT ?", (limit,)
    )
    return [dict(r) for r in cur.fetchall()]


def locks_for_car(conn: sqlite3.Connection, car_no: str) -> list[dict[str, Any]]:
    like = f"%{car_no}%"
    cur = conn.execute(
        "SELECT * FROM mutex_marks WHERE lock_name LIKE ? ORDER BY id DESC LIMIT 20",
        (like,),
    )
    return [dict(r) for r in cur.fetchall()]


def locks_for_booth(conn: sqlite3.Connection, booth: str) -> list[dict[str, Any]]:
    like = f"%{booth}%"
    cur = conn.execute(
        "SELECT * FROM mutex_marks WHERE lock_name LIKE ? ORDER BY id DESC LIMIT 20",
        (like,),
    )
    return [dict(r) for r in cur.fetchall()]