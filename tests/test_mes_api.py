"""tileglaze MES API 冒烟。"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# 测试库隔离
os.environ.setdefault("TILEGLAZE_TEST", "1")
TEST_DB = Path(__file__).resolve().parents[1] / "data" / "test_tileglaze.db"
if TEST_DB.exists():
    TEST_DB.unlink()

from app import app  # noqa: E402

client = TestClient(app)


@pytest.fixture(scope="module")
def token():
    r = client.post("/api/login", json={"username": "glaze01", "password": "glaze01"})
    assert r.status_code == 200
    return r.json()["token"]


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["line"] == "tileglaze"
    assert body["ui"]["theme"] == "kiln_green_dark"


def test_mes_runs_query(token):
    h = {"X-Token": token}
    r = client.get("/api/mes/runs?status=kiln_in", headers=h)
    assert r.status_code == 200
    body = r.json()
    assert "items" in body
    assert isinstance(body["items"], list)


def test_mes_run_detail(token):
    h = {"X-Token": token}
    lst = client.get("/api/mes/runs", headers=h).json()["items"]
    assert lst
    rid = lst[0]["id"]
    d = client.get(f"/api/mes/runs/{rid}", headers=h)
    assert d.status_code == 200
    assert "run" in d.json()


def test_mes_cars(token):
    r = client.get("/api/mes/cars", headers={"X-Token": token})
    assert r.status_code == 200
    assert len(r.json()["items"]) >= 1


def test_mes_reclaim(token):
    r = client.get("/api/mes/reclaim", headers={"X-Token": token})
    assert r.status_code == 200
    assert "items" in r.json()


def test_stubs():
    r = client.get("/api/mes/stubs")
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 15
    assert all(i.get("stub") for i in items)


def test_login_fail():
    r = client.post("/api/login", json={"username": "x", "password": "y"})
    assert r.status_code == 401
