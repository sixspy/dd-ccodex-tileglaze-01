"""tileglaze-01 · 红测乙：淋釉批次不得把 28cP 涂成可淋假绿。

口径（乙写法，影子扣留）：低杯读只许进入影子扣留匣（shadow_bins，
promoted=0 冻住），开淋行升正前冻住，杯读补齐后才原子升正。
淋釉批次页只看灯色：28cP → 灰灯（不可淋），达标且正式升正 → 绿灯。

与甲测试的正确性口径不混用：本文件断言影子匣与灯色，不假设整笔回滚。
"""
from __future__ import annotations

import app as app_mod


def _run_id_by_no(conn, run_no: str) -> int:
    row = conn.execute(
        "SELECT id FROM glaze_runs WHERE run_no=?", (run_no,)
    ).fetchone()
    assert row is not None
    return int(row["id"])


def _pin_draft(conn, run_no: str, cp: float) -> int:
    """复位场景：批次回 draft、杯读钉到指定值，排除种子预置 spraying 干扰。"""
    rid = _run_id_by_no(conn, run_no)
    conn.execute(
        "UPDATE glaze_runs SET status='draft', viscosity_cp=? WHERE id=?",
        (cp, rid),
    )
    conn.commit()
    return rid


def _shadow_rows(conn, run_no: str) -> list[dict]:
    return [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM shadow_bins WHERE kind='visc_hold' AND payload LIKE ?",
            (f"%{run_no}%",),
        ).fetchall()
    ]


def test_repro_lamp_must_be_grey_at_28cp(client, token):
    """复现题面：28cP 的 TG-2026-1204-02 开淋灯却亮绿——红相应为灰。"""
    conn = app_mod._conn
    rid = _pin_draft(conn, "TG-2026-1204-02", 28.0)

    r = client.get("/api/mes/runs", headers={"X-Token": token})
    assert r.status_code == 200
    row = next(x for x in r.json()["items"] if x["run_no"] == "TG-2026-1204-02")
    # 灯色字段：open_lamp ∈ {"green","grey"}；28cP 必须灰
    assert row["open_lamp"] == "grey", (
        f"淋釉批次把 28cP 涂成了可淋假绿：open_lamp={row.get('open_lamp')}"
    )


def test_low_cup_read_lands_in_shadow_bin_frozen(client, token):
    """乙口径：28cP 开淋只许进影子扣留匣，promoted=0 冻住，正式行零增。"""
    conn = app_mod._conn
    rid = _pin_draft(conn, "TG-2026-1204-02", 28.0)
    before_status = conn.execute(
        "SELECT status FROM glaze_runs WHERE id=?", (rid,)
    ).fetchone()[0]
    assert before_status == "draft"

    r = client.post(
        f"/api/mes/runs/{rid}/open",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    # 乙写法不抛整笔失败：请求被受理，但落影子匣而非正式行
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["ok"] is True
    assert body["held"] is True
    assert body["promoted"] is False

    bins = _shadow_rows(conn, "TG-2026-1204-02")
    assert len(bins) == 1, "低杯读必须进入影子扣留匣"
    assert bins[0]["promoted"] == 0, "杯读未补齐前影子行必须冻住"

    # 正式开淋行零增：状态不得前进到 spraying
    after = conn.execute(
        "SELECT status FROM glaze_runs WHERE id=?", (rid,)
    ).fetchone()[0]
    assert after == before_status
    assert after != "spraying"
    # 灯仍灰
    lst = client.get("/api/mes/runs", headers={"X-Token": token}).json()["items"]
    row = next(x for x in lst if x["run_no"] == "TG-2026-1204-02")
    assert row["open_lamp"] == "grey"


def test_promotion_only_after_cup_read_completed_atomically(client, token):
    """杯读补齐（>=35cP）后，影子行才原子升正：promoted=1 且正式行进 spraying。"""
    conn = app_mod._conn
    rid = _pin_draft(conn, "TG-2026-1204-02", 28.0)

    # 先扣留
    r1 = client.post(
        f"/api/mes/runs/{rid}/open",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    assert r1.status_code == 200 and r1.json()["held"] is True
    assert _shadow_rows(conn, "TG-2026-1204-02")[0]["promoted"] == 0

    # 补齐杯读后升正
    r2 = client.post(
        f"/api/mes/runs/{rid}/promote",
        headers={"X-Token": token},
        json={"viscosity_cp": 36.5, "operator": "glaze01"},
    )
    assert r2.status_code == 200, r2.text
    promoted = r2.json()
    assert promoted["ok"] is True
    assert promoted["promoted"] is True
    assert promoted["run"]["status"] == "spraying"

    bin_row = _shadow_rows(conn, "TG-2026-1204-02")[0]
    assert bin_row["promoted"] == 1, "补齐后影子行须原子升正"

    # 升正后灯才绿
    lst = client.get("/api/mes/runs", headers={"X-Token": token}).json()["items"]
    row = next(x for x in lst if x["run_no"] == "TG-2026-1204-02")
    assert row["open_lamp"] == "green"
    assert row["viscosity_cp"] == 36.5


def test_promotion_still_blocked_when_cup_remains_low(client, token):
    """杯读仍低于阈值时，升正请求必须被拒，影子行继续冻住。"""
    conn = app_mod._conn
    rid = _pin_draft(conn, "TG-2026-1204-02", 28.0)
    client.post(
        f"/api/mes/runs/{rid}/open",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    r = client.post(
        f"/api/mes/runs/{rid}/promote",
        headers={"X-Token": token},
        json={"viscosity_cp": 30.0, "operator": "glaze01"},
    )
    assert r.status_code == 400
    assert _shadow_rows(conn, "TG-2026-1204-02")[0]["promoted"] == 0


def test_green_lamp_never_derived_from_shadow_only(client, token):
    """只要正式行未升正，哪怕存在影子扣留记录，灯也不得变绿。"""
    conn = app_mod._conn
    rid = _pin_draft(conn, "TG-2026-1204-02", 28.0)
    client.post(
        f"/api/mes/runs/{rid}/open",
        headers={"X-Token": token},
        json={"viscosity_cp": 28.0, "operator": "glaze01"},
    )
    lst = client.get("/api/mes/runs", headers={"X-Token": token}).json()["items"]
    row = next(x for x in lst if x["run_no"] == "TG-2026-1204-02")
    assert row["open_lamp"] != "green"
