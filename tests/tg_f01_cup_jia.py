"""tileglaze-01 · 红测甲：淋釉线服务不得把低杯读记成已开淋。

口径（甲写法，正式开淋落账）：开淋落账与杯读齐套捆进同一数据库事务，
杯读不够（< 35cP，阈值见 mes_validators.VISC_MIN_CP）则整笔失败，
正式开淋行零增——run_events 不落「开淋」事件，glaze_runs 不进 spraying。

复现锚点：种子批次 TG-2026-1204-02 在 28cP 时仍被开淋（假绿）。
甲写路由 POST /api/mes/runs/{id}/open_tx；与乙写影子路由 /open 口径不混用。
"""
from __future__ import annotations

import app as app_mod
from backend.mes import glaze_line
from backend.mes.mes_validators import VISC_MIN_CP


def _run_id_by_no(conn, run_no: str) -> int:
    row = conn.execute(
        "SELECT id FROM glaze_runs WHERE run_no=?", (run_no,)
    ).fetchone()
    assert row is not None
    return int(row["id"])


def _open_events(conn, run_id: int) -> list[dict]:
    return [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM run_events WHERE run_id=? AND event_type='glaze_open'",
            (run_id,),
        ).fetchall()
    ]


def _pin_draft_low(conn, run_no: str = "TG-2026-1204-02", cp: float = 28.0) -> int:
    """把场景钉在题面：薄皮未刮、杯读 28cP、批次仍草稿（开淋阀灰）。"""
    rid = _run_id_by_no(conn, run_no)
    conn.execute(
        "UPDATE glaze_runs SET status='draft', viscosity_cp=? WHERE id=?",
        (cp, rid),
    )
    conn.commit()
    return rid


def test_repro_tg_2026_1204_02_low_cup_must_not_open(client, token):
    """复现题面：TG-2026-1204-02 在 28cP 时仍被开淋——红相应被整笔闸住。"""
    conn = app_mod._conn
    rid = _pin_draft_low(conn)
    assert 28.0 < VISC_MIN_CP

    r = client.post(
        f"/api/mes/runs/{rid}/open_tx",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    assert r.status_code == 400, f"低杯读开淋必须整笔失败，实得 {r.status_code}: {r.text}"
    assert r.json()["ok"] is False

    # 正式开淋行零增：无 glaze_open 事件
    assert _open_events(conn, rid) == []
    # 批次不得被记成 spraying（已开淋）
    after = glaze_line.get_run(conn, rid)
    assert after["status"] != "spraying", "28cP 低杯读被淋釉线服务记成了已开淋"
    assert after["status"] == "draft"


def test_low_cup_read_never_creates_formal_open_row(client, token):
    """甲口径核心：失败事务不得留下任何正式开淋痕迹。"""
    conn = app_mod._conn
    rid = _pin_draft_low(conn)
    before = conn.execute(
        "SELECT COUNT(*) FROM run_events WHERE run_id=?", (rid,)
    ).fetchone()[0]

    r = client.post(
        f"/api/mes/runs/{rid}/open_tx",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    assert r.status_code == 400

    after = conn.execute(
        "SELECT COUNT(*) FROM run_events WHERE run_id=?", (rid,)
    ).fetchone()[0]
    assert after == before, "整笔失败后 run_events 行数不得增加"
    assert _open_events(conn, rid) == []
    # 也不得误入影子匣：甲乙口径不混用
    shadow = conn.execute(
        "SELECT COUNT(*) FROM shadow_bins WHERE kind='visc_hold'"
    ).fetchone()[0]
    assert shadow == 0, "甲写法整笔失败不得在影子匣留痕"


def test_good_cup_read_opens_formally_in_one_transaction(client, token):
    """对照：42.5cP 达标时，开淋落账与杯读同笔提交，正式行可查。"""
    conn = app_mod._conn
    rid = _run_id_by_no(conn, "TG-2026-1204-01")
    r = client.post(
        f"/api/mes/runs/{rid}/open_tx",
        headers={"X-Token": token},
        json={"viscosity_cp": 42.5, "operator": "glaze01"},
    )
    assert r.status_code == 200, r.text
    opened = r.json()
    assert opened["ok"] is True
    assert opened["run"]["status"] == "spraying"

    # 同笔事务：事件与状态都落库
    events = _open_events(conn, rid)
    assert len(events) == 1
    assert "42.5" in events[0]["detail"]
    assert glaze_line.get_run(conn, rid)["status"] == "spraying"


def test_viewer_seat_cannot_open(client, token):
    """只读席位扳扳手必须被拒（登录核对工号/角色）。"""
    rv = client.post("/api/login", json={"username": "view01", "password": "view01"})
    vtoken = rv.json()["token"]
    conn = app_mod._conn
    rid = _run_id_by_no(conn, "TG-2026-1204-01")
    r = client.post(
        f"/api/mes/runs/{rid}/open_tx",
        headers={"X-Token": vtoken},
        json={"viscosity_cp": 42.5, "operator": "view01"},
    )
    assert r.status_code == 401
    assert _open_events(conn, rid) == []
