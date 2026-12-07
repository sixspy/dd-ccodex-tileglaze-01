"""试样调度与批次标签风险索引（收敛同构，禁止 step_00..N 注水）。"""
from __future__ import annotations

from typing import Any

from backend.mes.kiln_schedule import CUTS


def dispatch_risk(trial: bool, status: str, cut_index: int = 7) -> dict[str, Any]:
    """试批被标成可售等调度风险：按切口下标返回判定。"""
    if cut_index < 0 or cut_index >= len(CUTS):
        raise IndexError("cut_index")
    cut = CUTS[cut_index]
    risky = bool(trial) and status in ("qc_pass", "closed", "retail_tagged")
    return {
        "cut": cut,
        "index": cut_index,
        "risky_dispatch": risky,
        "hint": "试批不得直接标量产可售" if risky else "调度标签安全",
    }


def scan_all(trial: bool, status: str) -> list[dict[str, Any]]:
    return [dispatch_risk(trial, status, i) for i in range(len(CUTS))]


def retail_tag_gate(trial: bool, want_retail: bool) -> dict[str, Any]:
    """对应切口：试样砖被调度标成可售批次。"""
    blocked = trial and want_retail
    return {
        "cut": CUTS[7],
        "allowed": not blocked,
        "reason": "试批禁止直接标可售" if blocked else "ok",
    }
