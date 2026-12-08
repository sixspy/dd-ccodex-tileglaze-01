#!/usr/bin/env python3
"""并发双请求对打脚本 · tileglaze-01。

两只扳手同时扳开喷釉位 SP-01（booth_race 切口），验证互斥车道服务：
恰一胜（200 占住）一负（409 拒绝），spray_booths.holder 唯一，
mutex_marks 留一条 winner/loser 痕。

脚本自建临时库与 TestClient，不读写生产 data/tileglaze.db。
用 `python -I` 运行，退出码 0 表示互斥成立，1 表示出现双占（假绿）。
"""
from __future__ import annotations

import json
import sys
import tempfile
import threading
from pathlib import Path

# 纯工具脚本：把临时库路径注入后再导入 app
_TMP = Path(tempfile.mkdtemp(prefix="race_tg_f01_"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app import app  # noqa: E402
from backend.bootstrap import db as db_boot  # noqa: E402
import app as app_mod  # noqa: E402

BOOTH = "SP-01"


def _fresh_client() -> TestClient:
    db_boot.DB_PATH = _TMP / "race_tg_f01.db"
    db_boot.DATA = _TMP
    if db_boot.DB_PATH.exists():
        db_boot.DB_PATH.unlink()
    app_mod._conn = None
    app_mod._conn = db_boot.bootstrap()
    return TestClient(app)


def main() -> int:
    client = _fresh_client()
    token = client.post(
        "/api/login", json={"username": "glaze01", "password": "glaze01"}
    ).json()["token"]
    headers = {"X-Token": token}

    # 先把 SP-01 腾空
    conn = app_mod._conn
    conn.execute(
        "UPDATE spray_booths SET holder='', last_token=NULL, formal=0 WHERE booth_code=?",
        (BOOTH,),
    )
    conn.commit()

    results: list[dict] = []
    barrier = threading.Barrier(2)
    lock = threading.Lock()

    def pull(operator: str) -> None:
        barrier.wait(timeout=5)
        r = client.post(
            f"/api/mes/booths/{BOOTH}/claim",
            headers=headers,
            json={"operator": operator},
        )
        with lock:
            results.append({"operator": operator, "status": r.status_code, "body": r.json()})

    t1 = threading.Thread(target=pull, args=("学徒甲-glaze01",))
    t2 = threading.Thread(target=pull, args=("学徒乙-glaze02",))
    t1.start(); t2.start()
    t1.join(timeout=10); t2.join(timeout=10)

    holder = dict(
        conn.execute(
            "SELECT * FROM spray_booths WHERE booth_code=?", (BOOTH,)
        ).fetchone()
    )
    marks = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM mutex_marks WHERE lock_name LIKE ?", (f"%{BOOTH}%",)
        ).fetchall()
    ]

    report = {
        "booth": BOOTH,
        "responses": sorted(results, key=lambda x: x["status"]),
        "final_holder": holder.get("holder"),
        "mutex_marks": marks,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    statuses = sorted(x["status"] for x in results)
    ok_mutex = statuses == [200, 409] and len(marks) == 1 and bool(holder.get("holder"))
    if ok_mutex:
        print("\n互斥成立：恰一名学徒扳开 SP-01，另一名被 409 拒绝。")
        return 0
    print("\n双占假绿：两只扳手同时扳开了 SP-01，互斥车道失效。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
