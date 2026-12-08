"""tileglaze-01 · 红测丙：互斥车道服务不得让两名学徒同时扳开喷釉位 SP-01。

切口「双请求抢喷釉位」：同一喷釉位同一时刻只允许一个持扳手者。
并发双请求对打时，必须恰有一方成功、另一方被拒（互斥），
败者留 mutex_marks 痕迹，spray_booths.holder 最终唯一。
"""
from __future__ import annotations

import threading
import time

import app as app_mod


def _booth(conn, code="SP-01"):
    row = conn.execute(
        "SELECT * FROM spray_booths WHERE booth_code=?", (code,)
    ).fetchone()
    assert row is not None
    return dict(row)


def _reset_booth_free(conn, code="SP-01"):
    """彻底复位：喷釉位腾空，并清掉上一轮互斥痕，避免串轮。"""
    conn.execute(
        "UPDATE spray_booths SET holder='', last_token=NULL, formal=0 WHERE booth_code=?",
        (code,),
    )
    conn.execute(
        "DELETE FROM mutex_marks WHERE lock_name LIKE ?", (f"%{code}%",)
    )
    conn.commit()


def test_concurrent_two_apprentices_cannot_both_open_sp01(client, token):
    """两只扳手并发对打 SP-01：恰一胜一负，不得双绿。"""
    conn = app_mod._conn
    _reset_booth_free(conn, "SP-01")

    results: list[dict] = []
    errors: list[Exception] = []
    barrier = threading.Barrier(2)

    def pull_wrench(operator: str):
        try:
            barrier.wait(timeout=5)
            r = client.post(
                "/api/mes/booths/SP-01/claim",
                headers={"X-Token": token},
                json={"operator": operator},
            )
            results.append(
                {
                    "operator": operator,
                    "status": r.status_code,
                    "body": r.json() if r.headers.get("content-type", "").startswith(
                        "application/json"
                    ) else {},
                }
            )
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    t1 = threading.Thread(target=pull_wrench, args=("glaze01",))
    t2 = threading.Thread(target=pull_wrench, args=("glaze02",))
    t1.start(); t2.start()
    t1.join(timeout=10); t2.join(timeout=10)

    assert not errors, f"并发请求出现异常：{errors!r}"
    assert len(results) == 2

    statuses = sorted(x["status"] for x in results)
    # 互斥：恰一个 200（占住），另一个 409（冲突拒绝）
    assert statuses == [200, 409], f"SP-01 未互斥，两请求状态={statuses}"

    winners = [x for x in results if x["status"] == 200]
    losers = [x for x in results if x["status"] == 409]
    assert len(winners) == 1 and len(losers) == 1
    assert winners[0]["body"]["holder"] in ("glaze01", "glaze02")

    # 库里持扳手者唯一
    booth = _booth(conn, "SP-01")
    assert booth["holder"] == winners[0]["body"]["holder"]

    # 败者留互斥痕
    marks = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM mutex_marks WHERE lock_name LIKE ?", ("%SP-01%",)
        ).fetchall()
    ]
    assert len(marks) == 1
    assert marks[0]["winner"] == winners[0]["body"]["holder"]
    assert marks[0]["loser"] == losers[0]["operator"]


def test_second_sequential_claim_rejected_until_release(client, token):
    """串行场景：占住后后来者必须等释放，不能直接覆盖 holder。"""
    conn = app_mod._conn
    _reset_booth_free(conn, "SP-01")

    r1 = client.post(
        "/api/mes/booths/SP-01/claim",
        headers={"X-Token": token},
        json={"operator": "glaze01"},
    )
    assert r1.status_code == 200
    r2 = client.post(
        "/api/mes/booths/SP-01/claim",
        headers={"X-Token": token},
        json={"operator": "glaze02"},
    )
    assert r2.status_code == 409
    assert _booth(conn, "SP-01")["holder"] == "glaze01"

    # 释放后下一名学徒才能扳开
    r3 = client.post(
        "/api/mes/booths/SP-01/release",
        headers={"X-Token": token},
        json={"operator": "glaze01"},
    )
    assert r3.status_code == 200
    assert _booth(conn, "SP-01")["holder"] == ""
    r4 = client.post(
        "/api/mes/booths/SP-01/claim",
        headers={"X-Token": token},
        json={"operator": "glaze02"},
    )
    assert r4.status_code == 200
    assert _booth(conn, "SP-01")["holder"] == "glaze02"


def test_race_repeated_never_double_holder(client, token):
    """重复对打多轮，任何一轮都不得出现双占。"""
    conn = app_mod._conn
    for round_no in range(5):
        _reset_booth_free(conn, "SP-01")
        outcomes: list[int] = []
        barrier = threading.Barrier(2)
        lock = threading.Lock()

        def pull(operator: str):
            barrier.wait(timeout=5)
            r = client.post(
                "/api/mes/booths/SP-01/claim",
                headers={"X-Token": token},
                json={"operator": operator},
            )
            with lock:
                outcomes.append(r.status_code)

        t_a = threading.Thread(target=pull, args=("opa",))
        t_b = threading.Thread(target=pull, args=("opb",))
        t_a.start(); t_b.start(); t_a.join(timeout=10); t_b.join(timeout=10)
        time.sleep(0)
        assert sorted(outcomes) == [200, 409], f"第{round_no}轮互斥失败：{outcomes}"
        holder = _booth(conn, "SP-01")["holder"]
        assert holder in ("opa", "opb")
