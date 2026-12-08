"""tileglaze-01 红测共享夹具：每用例一只全新临时库，绝不碰生产 data/tileglaze.db。"""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import app
from backend.bootstrap import db as db_boot
import app as app_mod


@pytest.fixture()
def isolated_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_tg_f01.db"
    monkeypatch.setattr(db_boot, "DB_PATH", db_path)
    monkeypatch.setattr(db_boot, "DATA", db_path.parent)
    app_mod._conn = None
    conn = db_boot.bootstrap()
    app_mod._conn = conn
    yield conn
    app_mod._conn = None
    conn.close()


@pytest.fixture()
def client(isolated_db):
    return TestClient(app)


@pytest.fixture()
def token(client):
    # 登录核对淋釉甲班工号 glaze01（display_name=淋釉甲班）
    r = client.post("/api/login", json={"username": "glaze01", "password": "glaze01"})
    assert r.status_code == 200
    body = r.json()
    assert body["user"]["display_name"] == "淋釉甲班"
    return body["token"]
