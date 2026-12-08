"""瓷砖施釉窑台 · FastAPI（MES 查询串风格）。"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.bootstrap.db import bootstrap, table_counts
from backend.bootstrap import operators
from backend.mes import (
    glaze_line,
    kiln_cars,
    kiln_schedule,
    mutex_lane,
    qc_delta,
    reclaim,
    recipe_points,
    shadow_hold,
    spray_booth,
    tile_dispatch,
    formatters,
)
from backend.mes.cut_hooks import visc_glaze_stub
from backend.mes.cut_hooks import delta_sign_stub
from backend.mes.cut_hooks import gun_center_stub
from backend.mes.cut_hooks import glaze_seal_stub
from backend.mes.cut_hooks import scale_empty_stub
from backend.mes.cut_hooks import pressure_heat_stub
from backend.mes.cut_hooks import car_race_stub
from backend.mes.cut_hooks import trial_tile_stub
from backend.mes.cut_hooks import dual_tile_stub
from backend.mes.cut_hooks import mis_glaze_stub
from backend.mes.cut_hooks import delta_prefill_stub
from backend.mes.cut_hooks import pail_line_stub
from backend.mes.cut_hooks import booth_race_stub
from backend.mes.cut_hooks import wet_align_stub
from backend.mes.cut_hooks import clean_next_stub
from backend.mes.glaze_line import ViscosityRuleError
from backend.mes.mutex_lane import BoothBusyError

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend"

app = FastAPI(title="瓷砖施釉窑台", version="1.0.0")
_conn: sqlite3.Connection | None = None


class RuleError(Exception):
    pass


def conn() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = bootstrap()
    return _conn


@app.on_event("startup")
def _startup() -> None:
    conn()


def _token(authorization: str | None = None, x_token: str | None = None) -> str | None:
    if x_token:
        return x_token
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    return None


def _user(authorization: str | None = None, x_token: str | None = None, write: bool = False):
    try:
        return operators.require(_token(authorization, x_token), write=write)
    except PermissionError as e:
        raise HTTPException(401, str(e)) from e


@app.exception_handler(RuleError)
async def _rule(_: Request, exc: RuleError):
    return JSONResponse({"ok": False, "error": str(exc)}, status_code=400)


@app.exception_handler(ViscosityRuleError)
async def _visc(_: Request, exc: ViscosityRuleError):
    return JSONResponse({"ok": False, "error": str(exc)}, status_code=400)


@app.exception_handler(BoothBusyError)
async def _booth_busy(_: Request, exc: BoothBusyError):
    return JSONResponse({"ok": False, "error": str(exc)}, status_code=409)


class OpenGlazeBody(BaseModel):
    viscosity_cp: float
    operator: str


class ClaimBoothBody(BaseModel):
    operator: str


@app.post("/api/mes/runs/{run_id}/open")
def api_open_glaze(
    run_id: int,
    body: OpenGlazeBody,
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    """学徒扳开淋扳手（乙写法：低杯读进影子扣留匣，达标同笔正式开淋）。"""
    _user(authorization, x_token, write=True)
    try:
        return glaze_line.request_open_glaze(
            conn(), run_id, body.viscosity_cp, body.operator
        )
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@app.post("/api/mes/runs/{run_id}/open_tx")
def api_open_glaze_tx(
    run_id: int,
    body: OpenGlazeBody,
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    """甲写法：杯读与开淋落账同库事务，杯读不够整笔失败、正式行零增。"""
    _user(authorization, x_token, write=True)
    try:
        return glaze_line.open_glaze_tx(
            conn(), run_id, body.viscosity_cp, body.operator
        )
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@app.post("/api/mes/runs/{run_id}/promote")
def api_promote_glaze(
    run_id: int,
    body: OpenGlazeBody,
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    """杯读补齐后把冻住的影子行原子升正。"""
    _user(authorization, x_token, write=True)
    try:
        return glaze_line.promote_glaze(
            conn(), run_id, body.viscosity_cp, body.operator
        )
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@app.post("/api/mes/booths/{booth}/claim")
def api_claim_booth(
    booth: str,
    body: ClaimBoothBody,
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    """互斥占用喷釉位：双请求对打恰一胜一负（409）。"""
    _user(authorization, x_token, write=True)
    try:
        return mutex_lane.claim_booth(conn(), booth, body.operator)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@app.post("/api/mes/booths/{booth}/release")
def api_release_booth(
    booth: str,
    body: ClaimBoothBody,
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token, write=True)
    try:
        return mutex_lane.release_booth(conn(), booth, body.operator)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


class LoginBody(BaseModel):
    username: str
    password: str


@app.post("/api/login")
def api_login(body: LoginBody):
    try:
        return operators.login(conn(), body.username, body.password)
    except PermissionError as e:
        raise HTTPException(401, str(e)) from e


@app.exception_handler(PermissionError)
async def _perm(_: Request, exc: PermissionError):
    return JSONResponse({"ok": False, "error": str(exc)}, status_code=401)


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "line": "tileglaze",
        "title": "瓷砖施釉窑台",
        "port": 13811,
        "ui": formatters.export_meta(),
    }


@app.get("/api/mes/runs")
def api_mes_runs(
    status: str | None = Query(default=None),
    q: str | None = Query(default=None),
    car: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    items = glaze_line.list_runs(conn(), status=status, q=q, car=car)
    summary = glaze_line.status_summary(conn())
    return {
        "items": formatters.format_run_list(items),
        "summary": summary,
        "summary_text": formatters.brief_summary(summary),
        "filters": {"status": status, "q": q, "car": car},
    }


@app.get("/api/mes/runs/{run_id}")
def api_mes_run_detail(
    run_id: int,
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    try:
        return glaze_line.get_run_detail(conn(), run_id)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@app.get("/api/mes/cars")
def api_mes_cars(
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    return {"items": formatters.format_car_list(kiln_cars.list_cars(conn()))}


@app.get("/api/mes/reclaim")
def api_mes_reclaim(
    q: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    return {"items": formatters.format_reclaim_list(reclaim.list_reclaim(conn(), q=q))}


@app.get("/api/mes/booths")
def api_mes_booths(
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    return {"items": spray_booth.list_booths(conn())}


@app.get("/api/mes/schedule")
def api_mes_schedule(
    car: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    zones = kiln_schedule.all_profiles()
    timeline = kiln_schedule.timeline_for_car(car or "K-00", 5) if car else []
    return {"zones": zones, "timeline": timeline, "cuts": kiln_schedule.CUTS}


@app.get("/api/mes/mutex")
def api_mes_mutex(
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    return {"items": mutex_lane.recent(conn())}


@app.get("/api/mes/recipes")
def api_mes_recipes(
    car: str = Query(...),
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    try:
        return recipe_points.describe_points(conn(), car)
    except KeyError as e:
        raise HTTPException(404, str(e)) from e


@app.get("/api/mes/dispatch")
def api_mes_dispatch(
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    return {
        "rules": tile_dispatch.scan_all(False, "draft"),
        "trial_gate": tile_dispatch.retail_tag_gate(True, True),
        "table_counts": table_counts(conn()),
    }


@app.get("/api/mes/shadow")
def api_mes_shadow(
    authorization: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
):
    _user(authorization, x_token)
    return {"items": shadow_hold.list_bins(conn())}


@app.get("/api/mes/stubs")
def api_mes_stubs():
    return {
        "items": [
            {'module': 'visc_glaze_stub', **visc_glaze_stub.status()},
            {'module': 'delta_sign_stub', **delta_sign_stub.status()},
            {'module': 'gun_center_stub', **gun_center_stub.status()},
            {'module': 'glaze_seal_stub', **glaze_seal_stub.status()},
            {'module': 'scale_empty_stub', **scale_empty_stub.status()},
            {'module': 'pressure_heat_stub', **pressure_heat_stub.status()},
            {'module': 'car_race_stub', **car_race_stub.status()},
            {'module': 'trial_tile_stub', **trial_tile_stub.status()},
            {'module': 'dual_tile_stub', **dual_tile_stub.status()},
            {'module': 'mis_glaze_stub', **mis_glaze_stub.status()},
            {'module': 'delta_prefill_stub', **delta_prefill_stub.status()},
            {'module': 'pail_line_stub', **pail_line_stub.status()},
            {'module': 'booth_race_stub', **booth_race_stub.status()},
            {'module': 'wet_align_stub', **wet_align_stub.status()},
            {'module': 'clean_next_stub', **clean_next_stub.status()}
        ]
    }

@app.get("/api/mes/cut_hooks/visc_glaze_stub")
def hook_visc_glaze_stub():
    return visc_glaze_stub.status()


@app.get("/api/mes/cut_hooks/delta_sign_stub")
def hook_delta_sign_stub():
    return delta_sign_stub.status()


@app.get("/api/mes/cut_hooks/gun_center_stub")
def hook_gun_center_stub():
    return gun_center_stub.status()


@app.get("/api/mes/cut_hooks/glaze_seal_stub")
def hook_glaze_seal_stub():
    return glaze_seal_stub.status()


@app.get("/api/mes/cut_hooks/scale_empty_stub")
def hook_scale_empty_stub():
    return scale_empty_stub.status()


@app.get("/api/mes/cut_hooks/pressure_heat_stub")
def hook_pressure_heat_stub():
    return pressure_heat_stub.status()


@app.get("/api/mes/cut_hooks/car_race_stub")
def hook_car_race_stub():
    return car_race_stub.status()


@app.get("/api/mes/cut_hooks/trial_tile_stub")
def hook_trial_tile_stub():
    return trial_tile_stub.status()


@app.get("/api/mes/cut_hooks/dual_tile_stub")
def hook_dual_tile_stub():
    return dual_tile_stub.status()


@app.get("/api/mes/cut_hooks/mis_glaze_stub")
def hook_mis_glaze_stub():
    return mis_glaze_stub.status()


@app.get("/api/mes/cut_hooks/delta_prefill_stub")
def hook_delta_prefill_stub():
    return delta_prefill_stub.status()


@app.get("/api/mes/cut_hooks/pail_line_stub")
def hook_pail_line_stub():
    return pail_line_stub.status()


@app.get("/api/mes/cut_hooks/booth_race_stub")
def hook_booth_race_stub():
    return booth_race_stub.status()


@app.get("/api/mes/cut_hooks/wet_align_stub")
def hook_wet_align_stub():
    return wet_align_stub.status()


@app.get("/api/mes/cut_hooks/clean_next_stub")
def hook_clean_next_stub():
    return clean_next_stub.status()


@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


app.mount("/assets", StaticFiles(directory=str(FRONTEND / "assets")), name="assets")
