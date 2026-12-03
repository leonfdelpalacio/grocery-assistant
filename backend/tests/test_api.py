import pytest


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_pantry_crud(client):
    created = client.post("/api/pantry", json={"name": "milk", "quantity": 2, "unit": "l"})
    assert created.status_code == 201
    item_id = created.json()["id"]
    assert [i["name"] for i in client.get("/api/pantry").json()] == ["milk"]
    assert client.delete(f"/api/pantry/{item_id}").status_code == 204
    assert client.get("/api/pantry").json() == []


def test_delete_missing_returns_404(client):
    assert client.delete("/api/pantry/999").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": "   "},
        {"name": "x" * 101},
        {"name": "milk", "quantity": -1},
        {"name": "milk", "quantity": "a lot"},
        {"name": "milk", "unit": ""},
    ],
)
def test_add_item_rejects_invalid_payload(client, payload):
    assert client.post("/api/pantry", json=payload).status_code == 422
    assert client.get("/api/pantry").json() == []


def test_add_item_strips_whitespace(client):
    created = client.post("/api/pantry", json={"name": "  milk ", "unit": " l "}).json()
    assert (created["name"], created["unit"]) == ("milk", "l")
