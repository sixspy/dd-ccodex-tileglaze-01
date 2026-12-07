"""空桩 · 喷枪未对中禁记湿釉克重（tileglaze / gun_center_stub）。"""
from __future__ import annotations

from typing import Any

CUT = "喷枪未对中禁记湿釉克重"


def status() -> dict[str, Any]:
    return {"stub": True, "cut": CUT, "implemented": False, "module": "gun_center_stub"}


def attempt(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    raise NotImplementedError(f"空桩未接通：{CUT}")


def describe() -> str:
    return (
        "现状：本模块为空桩，正式落库须按题面择一写路径实现。"
        f"切口：喷枪未对中禁记湿釉克重。"
    )
