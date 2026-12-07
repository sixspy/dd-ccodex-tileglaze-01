"""窑段程控与升温段只读模型（窑压反馈断禁开升温段等题面参照）。"""
from __future__ import annotations

from typing import Any

ZONES = ["Z0预热", "Z1升温", "Z2保温", "Z3降温", "Z4出窑"]

CUTS = [
    "釉浆粘度未达禁开淋釉",
    "色差样未回禁盖窑后合格",
    "喷枪未对中禁记湿釉克重",
    "窑车结批后禁改釉方点",
    "克重秤空读禁用估算顶替",
    "窑压反馈断禁开升温段",
    "同窑车双路抢装车",
    "试样砖被调度标成可售批次",
    "出窑缺粘度加色差双戳",
    "错釉须整车退回或影子扣留择一",
    "合格未盖前色差栏禁预填",
    "釉桶号跨线错挂致错源",
    "双请求抢喷釉位",
    "淋釉克重与回收釉须同笔对齐",
    "窑车未清扫禁装下一车",
]


def zone_profile(index: int) -> dict[str, Any]:
    if index < 0 or index >= len(ZONES):
        raise IndexError("zone")
    return {
        "zone": ZONES[index],
        "index": index,
        "heat_c_per_min": round(1.2 + index * 0.35, 2),
        "hold_min": 15 + index * 5,
    }


def all_profiles() -> list[dict[str, Any]]:
    return [zone_profile(i) for i in range(len(ZONES))]


def cut_text(i: int) -> str:
    return CUTS[i]


def heat_segment_guard(pressure_ok: bool, target_zone: str) -> dict[str, Any]:
    """升温段入口只读闸（正式写路径在 pressure_heat 空桩）。"""
    if target_zone not in ZONES[1:4]:
        return {"ok": True, "reason": "non_heat_segment"}
    if not pressure_ok:
        return {
            "ok": False,
            "reason": "pressure_down",
            "cut": CUTS[5],
            "message": "窑压反馈断时不得开升温段",
        }
    return {"ok": True, "reason": "pressure_ok"}


def timeline_slot(car_no: str, slot: int) -> dict[str, Any]:
    z = ZONES[slot % len(ZONES)]
    return {"car": car_no, "slot": slot, "zone": z, "eta_min": 10 + slot}


def timeline_for_car(car_no: str, slots: int = 5) -> list[dict[str, Any]]:
    return [timeline_slot(car_no, j) for j in range(slots)]


def segment_guard_for_cut(
    cut_index: int, pressure_ok: bool, viscosity: float | None
) -> dict[str, Any]:
    issues: list[str] = []
    if cut_index == 5 and not pressure_ok:
        issues.append("pressure_down")
    if cut_index == 0 and viscosity is not None and viscosity < 35:
        issues.append("visc_low")
    return {"cut": CUTS[cut_index], "ok": not issues, "issues": issues}