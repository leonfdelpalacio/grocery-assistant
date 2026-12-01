from fastapi.testclient import TestClient

from grocery_assistant.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_pantry_crud():
    created = client.post("/api/pantry", json={"name": "milk", "quantity": 2, "unit": "l"})
    assert created.status_code == 201
    item_id = created.json()["id"]
    assert any(i["id"] == item_id for i in client.get("/api/pantry").json())
    assert client.delete(f"/api/pantry/{item_id}").status_code == 204
