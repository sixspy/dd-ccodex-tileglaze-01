"""tileglaze-01 · 五页口径核对（后端断言）。

五页以喷釉位开头；淋釉批次只看灯色；窑车只核有没有误挂车；
回收釉不代替杯读；登录核对淋釉甲班工号。
"""
from __future__ import annotations

import app as app_mod


def _run_id_by_no(conn, run_no: str) -> int:
    row = conn.execute(
        "SELECT id FROM glaze_runs WHERE run_no=?", (run_no,)
    ).fetchone()
    assert row is not None
    return int(row["id"])


def test_page_one_is_booth_and_lamp_is_grey_at_28cp(client, token):
    """喷釉位页可查；28cP 批次灯色为灰（淋釉批次只看灯色）。"""
    booths = client.get("/api/mes/booths", headers={"X-Token": token})
    assert booths.status_code == 200
    codes = [b["booth_code"] for b in booths.json()["items"]]
    assert "SP-01" in codes  # 页上首位喷釉位存在

    conn = app_mod._conn
    rid = _run_id_by_no(conn, "TG-2026-1204-02")
    conn.execute(
        "UPDATE glaze_runs SET status='draft', viscosity_cp=28.0 WHERE id=?", (rid,)
    )
    conn.commit()
    runs = client.get("/api/mes/runs", headers={"X-Token": token}).json()["items"]
    row = next(x for x in runs if x["run_no"] == "TG-2026-1204-02")
    assert row["open_lamp"] == "grey"


def test_kiln_car_not_misattached_on_blocked_open(client, token):
    """低杯读被扣/被闸后，窑车不得误挂车（last_run_id/load_status 不被改动）。"""
    conn = app_mod._conn
    rid = _run_id_by_no(conn, "TG-2026-1204-02")
    before = dict(
        conn.execute(
            "SELECT car_no, last_run_id, load_status FROM kiln_cars WHERE car_no='K-11'"
        ).fetchone()
    )
    client.post(
        f"/api/mes/runs/{rid}/open",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    after = dict(
        conn.execute(
            "SELECT car_no, last_run_id, load_status FROM kiln_cars WHERE car_no='K-11'"
        ).fetchone()
    )
    assert after == before, "低杯读开淋不得误挂窑车"


def test_reclaim_cannot_substitute_cup_read(client, token):
    """回收釉数据存在也不能代替杯读：28cP 仍然灰、仍进影子匣。"""
    conn = app_mod._conn
    rid = _run_id_by_no(conn, "TG-2026-1204-02")
    conn.execute(
        "UPDATE glaze_runs SET status='draft', viscosity_cp=28.0, reclaim_g=500.0 WHERE id=?",
        (rid,),
    )
    conn.commit()
    # 确认确有回收釉记录（不依赖它做粘度判定）
    reclaim = client.get("/api/mes/reclaim", headers={"X-Token": token}).json()["items"]
    assert reclaim  # 回收釉有数据
    r = client.post(
        f"/api/mes/runs/{rid}/open",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    assert r.status_code == 200 and r.json()["held"] is True
    row = next(
        x
        for x in client.get("/api/mes/runs", headers={"X-Token": token}).json()["items"]
        if x["run_no"] == "TG-2026-1204-02"
    )
    assert row["open_lamp"] == "grey"


def test_login_verifies_glaze_jia_worker_id(client):
    """登录核对淋釉甲班工号 glaze01；错误工号 401。"""
    ok = client.post("/api/login", json={"username": "glaze01", "password": "glaze01"})
    assert ok.status_code == 200
    assert ok.json()["user"]["display_name"] == "淋釉甲班"
    bad = client.post("/api/login", json={"username": "glaze01", "password": "wrong"})
    assert bad.status_code == 401


def test_booth_mutex_mark_visible_on_page(client, token):
    """互斥车道服务留痕可在喷釉位页数据源读到（双请求抢位的胜/拒）。"""
    conn = app_mod._conn
    conn.execute(
        "UPDATE spray_booths SET holder='', last_token=NULL, formal=0 WHERE booth_code='SP-01'"
    )
    conn.execute("DELETE FROM mutex_marks WHERE lock_name LIKE 'booth:SP-01%'")
    conn.commit()
    r1 = client.post(
        "/api/mes/booths/SP-01/claim",
        headers={"X-Token": token},
        json={"operator": "glaze01"},
    )
    r2 = client.post(
        "/api/mes/booths/SP-01/claim",
        headers={"X-Token": token},
        json={"operator": "glaze02"},
    )
    assert r1.status_code == 200 and r2.status_code == 409
    marks = client.get("/api/mes/mutex", headers={"X-Token": token}).json()["items"]
    sp01 = [m for m in marks if m["lock_name"] == "booth:SP-01"]
    assert len(sp01) == 1
    assert sp01[0]["winner"] == "glaze01"
    assert sp01[0]["loser"] == "glaze02"
