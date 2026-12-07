"""淋釉/窑车/喷釉只读校验（MES 明细面板引用）。"""
from __future__ import annotations

import sqlite3
from typing import Any

VISC_MIN_CP = 35.0
WET_G_MAX = 2500.0


def check_viscosity(viscosity: float | None) -> dict[str, Any]:
    if viscosity is None:
        return {"ok": False, "code": "visc_missing", "message": "缺少粘度读数"}
    if viscosity < VISC_MIN_CP:
        return {
            "ok": False,
            "code": "visc_low",
            "message": f"粘度{viscosity}cP 低于开淋阈{VISC_MIN_CP}",
        }
    return {"ok": True, "code": "visc_ok", "message": "粘度达标"}


def check_wet_g(wet_g: float | None) -> dict[str, Any]:
    if wet_g is None:
        return {"ok": False, "code": "wet_missing", "message": "缺少湿釉克重"}
    if wet_g <= 0:
        return {"ok": False, "code": "wet_zero", "message": "湿釉克重须大于零"}
    if wet_g > WET_G_MAX:
        return {"ok": False, "code": "wet_high", "message": "湿釉克重超上限"}
    return {"ok": True, "code": "wet_ok", "message": "湿釉克重可读"}


def check_car_cleaned(conn: sqlite3.Connection, car_no: str | None) -> dict[str, Any]:
    if not car_no:
        return {"ok": False, "code": "car_missing", "message": "未挂窑车"}
    cur = conn.execute("SELECT cleaned FROM kiln_cars WHERE car_no=?", (car_no,))
    row = cur.fetchone()
    if not row:
        return {"ok": False, "code": "car_unknown", "message": "窑车未登记"}
    if not row["cleaned"]:
        return {"ok": False, "code": "car_dirty", "message": "窑车未清扫"}
    return {"ok": True, "code": "car_clean", "message": "窑车已清扫"}


def check_pressure(conn: sqlite3.Connection, car_no: str | None) -> dict[str, Any]:
    if not car_no:
        return {"ok": True, "code": "pressure_skip", "message": "无窑车跳过窑压"}
    cur = conn.execute("SELECT pressure_ok FROM kiln_cars WHERE car_no=?", (car_no,))
    row = cur.fetchone()
    if not row:
        return {"ok": False, "code": "pressure_unknown", "message": "窑车无窑压态"}
    if not row["pressure_ok"]:
        return {"ok": False, "code": "pressure_down", "message": "窑压反馈异常"}
    return {"ok": True, "code": "pressure_ok", "message": "窑压正常"}


def check_booth_centered(conn: sqlite3.Connection, booth: str | None) -> dict[str, Any]:
    if not booth:
        return {"ok": False, "code": "booth_missing", "message": "未指定喷釉位"}
    cur = conn.execute(
        "SELECT gun_centered FROM spray_booths WHERE booth_code=?", (booth,)
    )
    row = cur.fetchone()
    if not row:
        return {"ok": False, "code": "booth_unknown", "message": "喷釉位未登记"}
    if not row["gun_centered"]:
        return {"ok": False, "code": "gun_off", "message": "喷枪未对中"}
    return {"ok": True, "code": "gun_ok", "message": "喷枪已对中"}


def check_delta_returned(conn: sqlite3.Connection, run_id: int) -> dict[str, Any]:
    cur = conn.execute(
        "SELECT COUNT(*) AS n, SUM(returned) AS ret FROM delta_e_samples WHERE run_id=?",
        (run_id,),
    )
    row = cur.fetchone()
    n = row["n"] or 0
    ret = row["ret"] or 0
    if n == 0:
        return {"ok": False, "code": "delta_none", "message": "无色差样登记"}
    if ret < n:
        return {"ok": False, "code": "delta_pending", "message": "色差样未全部回传"}
    return {"ok": True, "code": "delta_ok", "message": "色差样已回"}


def check_align_pair(conn: sqlite3.Connection, run_id: int) -> dict[str, Any]:
    cur = conn.execute(
        "SELECT aligned FROM align_pairs WHERE run_id=? ORDER BY id DESC LIMIT 1",
        (run_id,),
    )
    row = cur.fetchone()
    if not row:
        return {"ok": False, "code": "align_missing", "message": "淋釉克重与回收釉未同笔"}
    if not row["aligned"]:
        return {"ok": False, "code": "align_open", "message": "对齐未完成"}
    return {"ok": True, "code": "align_ok", "message": "湿釉与回收已对齐"}


def check_trial_dispatch(run: dict[str, Any]) -> dict[str, Any]:
    if run.get("trial_flag") and run.get("status") == "qc_pass":
        return {
            "ok": False,
            "code": "trial_mislabel",
            "message": "试样砖勿标可售合格",
        }
    return {"ok": True, "code": "trial_ok", "message": "试样调度口径正常"}


def assemble_panel_checks(conn: sqlite3.Connection, run: dict[str, Any]) -> list[dict[str, Any]]:
    rid = int(run["id"])
    checks = [
        check_viscosity(run.get("viscosity_cp")),
        check_wet_g(run.get("wet_g")),
        check_car_cleaned(conn, run.get("car_no")),
        check_pressure(conn, run.get("car_no")),
        check_booth_centered(conn, run.get("spray_booth")),
        check_delta_returned(conn, rid),
        check_align_pair(conn, rid),
        check_trial_dispatch(run),
    ]
    return checks


def summarize_checks(checks: list[dict[str, Any]]) -> dict[str, Any]:
    failed = [c for c in checks if not c.get("ok")]
    return {
        "total": len(checks),
        "failed": len(failed),
        "passed": len(checks) - len(failed),
        "blocking_codes": [c["code"] for c in failed],
    }