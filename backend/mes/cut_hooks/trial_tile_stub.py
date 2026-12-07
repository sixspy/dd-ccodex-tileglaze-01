"""空桩 · 试样砖被调度标成可售批次（tileglaze / trial_tile_stub）。"""
from __future__ import annotations

from typing import Any

CUT = "试样砖被调度标成可售批次"


def status() -> dict[str, Any]:
    return {"stub": True, "cut": CUT, "implemented": False, "module": "trial_tile_stub"}


def attempt(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    raise NotImplementedError(f"空桩未接通：{CUT}")


def describe() -> str:
    return (
        "现状：本模块为空桩，正式落库须按题面择一写路径实现。"
        f"切口：试样砖被调度标成可售批次。"
    )
