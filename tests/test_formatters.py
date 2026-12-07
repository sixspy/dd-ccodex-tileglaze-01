"""格式化辅助。"""
from __future__ import annotations

from backend.mes import formatters


def test_status_label():
    assert formatters.status_label("kiln_in") == "窑内"
    assert formatters.format_run_row({"status": "qc_pass", "trial_flag": 1})["batch_kind"] == "试样"


def test_brief_summary():
    text = formatters.brief_summary({"kiln_in": 2, "draft": 1})
    assert "窑内" in text
    assert "2" in text


def test_numeric_display():
    assert "cP" in formatters.viscosity_display(42.5)
    assert formatters.wet_display(None) == "—"