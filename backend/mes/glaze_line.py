"""淋釉线批次 · MES 主表数据源。"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from backend.bootstrap.db import write_connect
from backend.mes.mes_validators import VISC_MIN_CP

STATUSES = ("draft", "spraying", "kiln_wait", "kiln_in", "kiln_out", "qc_pass", "qc_hold", "closed")

SHADOW_KIND = "visc_hold"


class ViscosityRuleError(Exception):
    """杯读未达开淋阈值（< VISC_MIN_CP）。"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_dict(cur: sqlite3.Cursor, row: sqlite3.Row) -> dict[str, Any]:
    return dict(zip([d[0] for d in cur.description], row))


def list_runs(
    conn: sqlite3.Connection,
    *,
    status: str | None = None,
    q: str | None = None,
    car: str | None = None,
    limit: int = 200,
    offset: int = 0,
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM glaze_runs WHERE 1=1"
    params: list[Any] = []
    if status:
        sql += " AND status=?"
        params.append(status)
    if car:
        sql += " AND car_no=?"
        params.append(car)
    if q:
        sql += " AND (run_no LIKE ? OR glaze_code LIKE ? OR note LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like, like])
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    cur = conn.execute(sql, params)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def get_run(conn: sqlite3.Connection, run_id: int) -> dict[str, Any]:
    cur = conn.execute("SELECT * FROM glaze_runs WHERE id=?", (run_id,))
    row = cur.fetchone()
    if not row:
        raise KeyError(f"批次#{run_id}不存在")
    return dict(row)


def get_run_detail(conn: sqlite3.Connection, run_id: int) -> dict[str, Any]:
    from backend.mes import mes_validators

    run = get_run(conn, run_id)
    stamps = conn.execute("SELECT * FROM stamp_rows WHERE run_id=?", (run_id,)).fetchall()
    events = conn.execute(
        "SELECT * FROM run_events WHERE run_id=? ORDER BY id DESC LIMIT 50", (run_id,)
    ).fetchall()
    samples = conn.execute(
        "SELECT * FROM delta_e_samples WHERE run_id=?", (run_id,)
    ).fetchall()
    align = conn.execute(
        "SELECT * FROM align_pairs WHERE run_id=? ORDER BY id DESC LIMIT 5", (run_id,)
    ).fetchall()
    checks = mes_validators.assemble_panel_checks(conn, run)
    return {
        "run": run,
        "stamps": [dict(r) for r in stamps],
        "events": [dict(r) for r in events],
        "delta_samples": [dict(r) for r in samples],
        "align_pairs": [dict(r) for r in align],
        "panel_checks": checks,
        "panel_summary": mes_validators.summarize_checks(checks),
    }


def log_event(conn: sqlite3.Connection, run_id: int, event_type: str, detail: str) -> None:
    conn.execute(
        "INSERT INTO run_events(run_id, event_type, detail, created_at) VALUES (?,?,?,?)",
        (run_id, event_type, detail, _now()),
    )
    conn.commit()


def create_run(conn: sqlite3.Connection, **fields: Any) -> dict[str, Any]:
    fields.setdefault("created_at", _now())
    fields.setdefault("updated_at", fields["created_at"])
    fields.setdefault("status", "draft")
    keys = list(fields.keys())
    vals = [fields[k] for k in keys]
    cur = conn.execute(
        f"INSERT INTO glaze_runs ({','.join(keys)}) VALUES ({','.join('?' for _ in keys)})",
        vals,
    )
    conn.commit()
    return get_run(conn, int(cur.lastrowid))


def update_run(conn: sqlite3.Connection, run_id: int, **fields: Any) -> dict[str, Any]:
    fields["updated_at"] = _now()
    sets = ", ".join(f"{k}=?" for k in fields)
    conn.execute(
        f"UPDATE glaze_runs SET {sets} WHERE id=?",
        [*fields.values(), run_id],
    )
    conn.commit()
    return get_run(conn, run_id)


def status_summary(conn: sqlite3.Connection) -> dict[str, int]:
    cur = conn.execute("SELECT status, COUNT(*) FROM glaze_runs GROUP BY status")
    return {row[0]: row[1] for row in cur.fetchall()}


# ---------------------------------------------------------------------------
# tileglaze-01 · 釉浆粘度未达禁开淋（乙写法：影子扣留 → 原子升正）
#
# 正确性口径（不得与甲写法混用）：
#   - 低杯读（< VISC_MIN_CP）只许进影子扣留匣 shadow_bins(kind='visc_hold',
#     promoted=0)，正式开淋行零增、glaze_runs 不前进到 spraying；
#   - 杯读补齐（>= VISC_MIN_CP）后才原子升正：同一事务内把影子行 promoted=1、
#     glaze_runs 置 spraying 并落 glaze_open 事件；
#   - 灯色 open_lamp 只由「正式行是否已升正且当前杯读达标」决定，
#     仅有影子扣留记录不得亮绿灯。
# ---------------------------------------------------------------------------

def _read_cup_ok(viscosity_cp: float | None) -> bool:
    return viscosity_cp is not None and float(viscosity_cp) >= VISC_MIN_CP


class _Tx:
    """显式事务上下文：在线程局部写连接上手动 BEGIN/COMMIT。"""

    def __init__(self):
        self.conn = write_connect()

    def __enter__(self):
        self.conn.execute("BEGIN")
        return self.conn

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()
        return False


def open_lamp_for(run: dict[str, Any]) -> str:
    """淋釉批次开淋灯色：green 可淋 / grey 灰（薄皮不刮掉，开淋阀保持灰）。"""
    if run.get("status") == "spraying" and _read_cup_ok(run.get("viscosity_cp")):
        return "green"
    return "grey"


def _active_shadow(conn: sqlite3.Connection, run_id: int) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM shadow_bins WHERE kind=? AND payload LIKE ? AND promoted=0"
        " ORDER BY id DESC LIMIT 1",
        (SHADOW_KIND, f'%"run_id": {run_id}%'),
    ).fetchone()


def open_glaze_tx(
    conn: sqlite3.Connection, run_id: int, viscosity_cp: float, operator: str
) -> dict[str, Any]:
    """甲写法：开淋落账与杯读同库事务，杯读不够则整笔失败、正式行零增。

    与乙写法（影子扣留 request_open_glaze）口径互斥，不混用：
    本函数低杯读直接抛 ViscosityRuleError，事务回滚，不留任何痕迹。
    """
    get_run(conn, run_id)
    if not _read_cup_ok(viscosity_cp):
        raise ViscosityRuleError(
            f"杯读{viscosity_cp}cP 低于开淋阈{VISC_MIN_CP}，整笔开淋失败（正式行零增）"
        )
    with _Tx():
        conn.execute(
            "UPDATE glaze_runs SET viscosity_cp=?, status='spraying', updated_at=? WHERE id=?",
            (float(viscosity_cp), _now(), run_id),
        )
        conn.execute(
            "INSERT INTO run_events(run_id, event_type, detail, created_at) VALUES (?,?,?,?)",
            (
                run_id,
                "glaze_open",
                f"正式开淋：杯读{viscosity_cp}cP 达标（阈{VISC_MIN_CP}），操作员{operator}",
                _now(),
            ),
        )
    return {"ok": True, "held": False, "promoted": True, "run": get_run(conn, run_id)}


def request_open_glaze(
    conn: sqlite3.Connection, run_id: int, viscosity_cp: float, operator: str
) -> dict[str, Any]:
    """乙写法：学徒扳开淋扳手。低杯读进影子匣冻住；达标则直接同笔正式开淋。"""
    run = get_run(conn, run_id)
    payload = json.dumps(
        {
            "run_id": run_id,
            "run_no": run["run_no"],
            "viscosity_cp": float(viscosity_cp),
            "operator": operator,
            "at": _now(),
        },
        ensure_ascii=False,
    )

    if not _read_cup_ok(viscosity_cp):
        # 乙口径：低杯读只许进影子扣留匣，正式行零增
        with _Tx():
            conn.execute(
                "INSERT INTO shadow_bins(kind, payload, promoted) VALUES (?,?,0)",
                (SHADOW_KIND, payload),
            )
        return {
            "ok": True,
            "held": True,
            "promoted": False,
            "run": get_run(conn, run_id),
            "reason": "visc_low_shadow_hold",
        }

    # 达标：杯读与开淋落账同笔事务提交（原子）
    return _promote_locked(conn, run_id, float(viscosity_cp), operator)


def promote_glaze(
    conn: sqlite3.Connection, run_id: int, viscosity_cp: float, operator: str
) -> dict[str, Any]:
    """杯读补齐后把冻住的影子行原子升正；仍不达标则拒绝并继续冻住。"""
    get_run(conn, run_id)  # 不存在抛 KeyError
    if not _read_cup_ok(viscosity_cp):
        raise ViscosityRuleError(
            f"杯读{viscosity_cp}cP 仍低于开淋阈{VISC_MIN_CP}，影子行继续冻住"
        )
    shadow = _active_shadow(conn, run_id)
    if shadow is None:
        raise ViscosityRuleError("无冻住的影子扣留记录，不能升正")
    return _promote_locked(conn, run_id, float(viscosity_cp), operator, shadow_id=shadow["id"])


def _promote_locked(
    conn: sqlite3.Connection,
    run_id: int,
    viscosity_cp: float,
    operator: str,
    shadow_id: int | None = None,
) -> dict[str, Any]:
    """单事务原子升正：影子行 promoted=1 + 批次 spraying + glaze_open 事件。"""
    with _Tx():  # 显式 BEGIN ... COMMIT，任一语句失败整体回滚
        if shadow_id is None:
            row = _active_shadow(conn, run_id)
            shadow_id = row["id"] if row else None
        if shadow_id is not None:
            conn.execute(
                "UPDATE shadow_bins SET promoted=1 WHERE id=? AND kind=?",
                (shadow_id, SHADOW_KIND),
            )
        conn.execute(
            "UPDATE glaze_runs SET viscosity_cp=?, status='spraying', updated_at=? WHERE id=?",
            (viscosity_cp, _now(), run_id),
        )
        conn.execute(
            "INSERT INTO run_events(run_id, event_type, detail, created_at) VALUES (?,?,?,?)",
            (
                run_id,
                "glaze_open",
                f"正式开淋：杯读{viscosity_cp}cP 达标（阈{VISC_MIN_CP}），操作员{operator}",
                _now(),
            ),
        )
    return {
        "ok": True,
        "held": False,
        "promoted": True,
        "run": get_run(conn, run_id),
    }


def sort_key_for(field: str) -> str:
    allowed = {"run_no", "car_no", "status", "viscosity_cp", "wet_g", "created_at"}
    return field if field in allowed else "id"

def viscosity_hint_0(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #0，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 0, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_1(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #1，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 1, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_2(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #2，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 2, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_3(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #3，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 3, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def viscosity_hint_4(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #4，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 4, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_5(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #5，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 5, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_6(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #6，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 6, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_7(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #7，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 7, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def viscosity_hint_8(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #8，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 8, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_9(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #9，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 9, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_10(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #10，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 10, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_11(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #11，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 11, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def viscosity_hint_12(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #12，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 12, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_13(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #13，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 13, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_14(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #14，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 14, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_15(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #15，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 15, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def viscosity_hint_16(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #16，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 16, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_17(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #17，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 17, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_18(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #18，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 18, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_19(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #19，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 19, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def viscosity_hint_20(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #20，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 20, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_21(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #21，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 21, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_22(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #22，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 22, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_23(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #23，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 23, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def viscosity_hint_24(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #24，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 24, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def spray_hint_25(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #25，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 25, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def kiln_hint_26(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #26，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 26, "ctx_keys": list(base.keys()), "domain": "tileglaze"}


def batch_hint_27(ctx: dict[str, object] | None = None) -> dict[str, object]:
    """glaze_line 领域提示 #27，供 policy/总览引用。"""
    base = ctx or {}
    return {"module": "glaze_line", "hint": 27, "ctx_keys": list(base.keys()), "domain": "tileglaze"}
