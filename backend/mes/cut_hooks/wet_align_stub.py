"""空桩 · 淋釉克重与回收釉须同笔对齐（tileglaze / wet_align_stub）。"""
from __future__ import annotations

from typing import Any

CUT = "淋釉克重与回收釉须同笔对齐"


def status() -> dict[str, Any]:
    return {"stub": True, "cut": CUT, "implemented": False, "module": "wet_align_stub"}


def attempt(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    raise NotImplementedError(f"空桩未接通：{CUT}")


def describe() -> str:
    return (
        "现状：本模块为空桩，正式落库须按题面择一写路径实现。"
        f"切口：淋釉克重与回收釉须同笔对齐。"
    )
