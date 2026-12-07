"""校验器与窑程只读单元测试。"""
from __future__ import annotations

from backend.bootstrap.db import bootstrap
from backend.mes import glaze_line, kiln_schedule, mes_validators


def test_viscosity_threshold():
    bad = mes_validators.check_viscosity(30.0)
    assert not bad["ok"]
    good = mes_validators.check_viscosity(40.0)
    assert good["ok"]


def test_heat_segment_pressure():
    blocked = kiln_schedule.heat_segment_guard(False, "Z1升温")
    assert not blocked["ok"]
    ok = kiln_schedule.heat_segment_guard(True, "Z1升温")
    assert ok["ok"]


def test_run_detail_has_checks():
    conn = bootstrap()
    runs = glaze_line.list_runs(conn)
    assert runs
    d = glaze_line.get_run_detail(conn, runs[0]["id"])
    assert "panel_checks" in d
    assert len(d["panel_checks"]) >= 5