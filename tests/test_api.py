import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client():
    return TestClient(create_app("examples/config.json"))


def reserve(client, rid="r1", sku="A", quantity=1):
    body = {"id": rid, "sku": sku, "quantity": quantity}
    return client.post("/reservations", json=body)


def test_success(client):
    response = reserve(client, quantity=5)
    assert (response.status_code, response.json()) == (201, {"id": "r1"})
    assert client.get("/state").json() == {"available": {"A": 0}, "active_ids": ["r1"]}
    response = client.delete("/reservations/r1")
    assert (response.status_code, response.content) == (204, b"")


@pytest.mark.parametrize(
    ("body", "status", "code"),
    [
        ({"rid": "r1", "sku": "X", "quantity": 0}, 409, "duplicate_id"),
        ({"rid": "r2", "sku": "X", "quantity": 0}, 404, "unknown_sku"),
        ({"rid": "r2", "quantity": 0}, 422, "invalid_quantity"),
        ({"rid": "r2", "quantity": 5}, 409, "insufficient_stock"),
    ],
)
def test_reserve_errors_keep_state(client, body, status, code):
    reserve(client)
    before = client.get("/state").json()
    response = reserve(client, **body)
    assert (response.status_code, response.json()) == (status, {"detail": code})
    assert client.get("/state").json() == before
    # отклонённый ID остаётся свободным
    if body["rid"] != "r1":
        assert reserve(client, rid=body["rid"]).status_code == 201


def test_cancel_not_active(client):
    before = client.get("/state").json()
    response = client.delete("/reservations/nope")
    assert (response.status_code, response.json()) == (404, {"detail": "not_active"})
    assert client.get("/state").json() == before


@pytest.mark.parametrize(
    "content",
    [
        '{"id":"r1","sku":"A"}',
        '{"id":"r1",',
        '{"id":"","sku":"A","quantity":1}',
        '{"id":"r1","sku":"A","quantity":"1"}',
    ],
)
def test_validation(client, content):
    headers = {"Content-Type": "application/json"}
    response = client.post("/reservations", content=content, headers=headers)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}


def test_control_scenario(client):
    assert reserve(client, "r1", quantity=5).status_code == 201
    response = reserve(client, "r2")
    assert response.json() == {"detail": "insufficient_stock"}
    assert response.status_code == 409
    assert client.get("/state").json() == {"available": {"A": 0}, "active_ids": ["r1"]}
    assert client.delete("/reservations/r1").status_code == 204
    assert reserve(client, "r2").status_code == 201
    assert client.get("/state").json() == {"available": {"A": 4}, "active_ids": ["r2"]}


def test_app_config(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    path.write_text('{"stock":{"B":2}}', encoding="utf-8")
    monkeypatch.setenv("APP_CONFIG", str(path))
    response = TestClient(create_app()).get("/state")
    assert response.json() == {"available": {"B": 2}, "active_ids": []}
