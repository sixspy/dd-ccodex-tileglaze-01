"""空桩 · 错釉须整车退回或影子扣留择一（tileglaze / mis_glaze_stub）。"""
from __future__ import annotations

from typing import Any

CUT = "错釉须整车退回或影子扣留择一"


def status() -> dict[str, Any]:
    return {"stub": True, "cut": CUT, "implemented": False, "module": "mis_glaze_stub"}


def attempt(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    raise NotImplementedError(f"空桩未接通：{CUT}")


def describe() -> str:
    return (
        "现状：本模块为空桩，正式落库须按题面择一写路径实现。"
        f"切口：错釉须整车退回或影子扣留择一。"
    )
