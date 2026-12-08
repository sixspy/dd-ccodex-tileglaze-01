"""MES 列表展示格式化（前后端共用逻辑）。"""
from __future__ import annotations

from typing import Any

from backend.mes.glaze_line import open_lamp_for

STATUS_ZH = {
    "draft": "草稿",
    "spraying": "淋釉中",
    "kiln_wait": "待进窑",
    "kiln_in": "窑内",
    "kiln_out": "已出窑",
    "qc_pass": "合格",
    "qc_hold": "扣留",
    "closed": "结案",
}


def status_label(code: str | None) -> str:
    if not code:
        return "—"
    return STATUS_ZH.get(code, code)


def format_run_row(row: dict[str, Any]) -> dict[str, Any]:
    out = dict(row)
    out["status_label"] = status_label(row.get("status"))
    out["open_lamp"] = open_lamp_for(row)
    if row.get("trial_flag"):
        out["batch_kind"] = "试样"
    else:
        out["batch_kind"] = "量产"
    return out


def format_run_list(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [format_run_row(r) for r in rows]


def format_car_row(row: dict[str, Any]) -> dict[str, Any]:
    out = dict(row)
    out["cleaned_label"] = "已清扫" if row.get("cleaned") else "待清扫"
    out["pressure_label"] = "窑压正常" if row.get("pressure_ok") else "窑压异常"
    return out


def format_car_list(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [format_car_row(r) for r in rows]


def format_reclaim_row(row: dict[str, Any]) -> dict[str, Any]:
    out = dict(row)
    out["aligned_label"] = "已对齐" if row.get("aligned") else "未对齐"
    return out


def format_reclaim_list(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [format_reclaim_row(r) for r in rows]


def brief_summary(counts: dict[str, int]) -> str:
    parts = [f"{status_label(k)}{v}批" for k, v in sorted(counts.items())]
    return "；".join(parts) if parts else "无在制批次"


def export_meta() -> dict[str, str]:
    """前端壳引用的域元数据。"""
    return {
        "line": "tileglaze",
        "ui": "mes_data_table",
        "theme": "kiln_green_dark",
        "login": "glaze01",
    }


def booth_label(holder: str | None) -> str:
    return holder if holder else "空闲"


def viscosity_display(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.1f} cP"


def wet_display(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.0f} g"