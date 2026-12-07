"""扩展 MES 路由。"""
from __future__ import annotations

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def _token():
    r = client.post("/api/login", json={"username": "glaze01", "password": "glaze01"})
    return r.json()["token"]


def test_schedule_endpoint():
    t = _token()
    r = client.get("/api/mes/schedule?car=K-08", headers={"X-Token": t})
    assert r.status_code == 200
    body = r.json()
    assert len(body["zones"]) == 5


def test_dispatch_endpoint():
    t = _token()
    r = client.get("/api/mes/dispatch", headers={"X-Token": t})
    assert r.status_code == 200
    assert len(r.json()["rules"]) == 15


def test_recipes_car():
    t = _token()
    r = client.get("/api/mes/recipes?car=K-08", headers={"X-Token": t})
    assert r.status_code == 200
    assert r.json()["car_no"] == "K-08"