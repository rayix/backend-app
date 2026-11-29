"""backend-app 自带接口测试（FastAPI TestClient，进程内运行，无需起服务）。"""
import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # 触发 lifespan：建表 + 种子数据
        yield c


def _register(client) -> tuple:
    user = f"u{uuid.uuid4().hex[:8]}"
    r = client.post("/api/register", json={
        "username": user, "email": f"{user}@example.com", "password": "123456",
    })
    assert r.status_code == 201, r.text
    r = client.post("/api/login", json={"username": user, "password": "123456"})
    assert r.status_code == 200, r.text
    return user, r.json()["access_token"]


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_and_login(client):
    _, token = _register(client)
    assert len(token) > 20


def test_register_duplicate_409(client):
    user, _ = _register(client)
    r = client.post("/api/register", json={
        "username": user, "email": f"{user}@example.com", "password": "123456",
    })
    assert r.status_code == 409


def test_register_short_password_422(client):
    r = client.post("/api/register", json={
        "username": "x1", "email": "x1@example.com", "password": "123",
    })
    assert r.status_code == 422


def test_login_wrong_password_401(client):
    user, _ = _register(client)
    r = client.post("/api/login", json={"username": user, "password": "wrong"})
    assert r.status_code == 401


def test_list_products_seeded(client):
    r = client.get("/api/products")
    assert r.status_code == 200
    assert len(r.json()) >= 3


def test_pagination(client):
    r = client.get("/api/products?limit=2&skip=0")
    assert r.status_code == 200
    assert len(r.json()) <= 2


def test_create_requires_auth(client):
    r = client.post("/api/products", json={"name": "x", "price": 1})
    assert r.status_code == 401


def test_create_invalid_price_422(client):
    _, token = _register(client)
    r = client.post("/api/products", headers={"Authorization": f"Bearer {token}"},
                    json={"name": "y", "price": -1})
    assert r.status_code == 422


def test_create_missing_name_422(client):
    _, token = _register(client)
    r = client.post("/api/products", headers={"Authorization": f"Bearer {token}"},
                    json={"price": 10})
    assert r.status_code == 422


def test_update_requires_auth(client):
    _, token = _register(client)
    h = {"Authorization": f"Bearer {token}"}
    pid = client.post("/api/products", headers=h, json={"name": "z", "price": 5}).json()["id"]
    r = client.put(f"/api/products/{pid}", json={"price": 6})
    assert r.status_code == 401


def test_product_crud_lifecycle(client):
    _, token = _register(client)
    h = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/products", headers=h, json={"name": "耳机", "price": 299, "stock": 20})
    assert r.status_code == 201
    pid = r.json()["id"]
    assert r.json()["name"] == "耳机"

    assert client.get(f"/api/products/{pid}").status_code == 200

    r = client.put(f"/api/products/{pid}", headers=h, json={"price": 259})
    assert r.status_code == 200 and r.json()["price"] == 259

    assert client.delete(f"/api/products/{pid}", headers=h).status_code == 204
    assert client.get(f"/api/products/{pid}").status_code == 404
