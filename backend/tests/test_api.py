import pytest
from sqlalchemy.exc import OperationalError

from grocery_assistant.db import get_session
from grocery_assistant.main import app


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"


def test_health_reports_unavailable_database(client):
    class BrokenSession:
        def exec(self, *_):
            raise OperationalError("SELECT 1", {}, Exception("db down"))

    app.dependency_overrides[get_session] = lambda: BrokenSession()
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["database"] == "unavailable"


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


def test_update_item_changes_only_given_fields(client):
    created = client.post("/api/pantry", json={"name": "milk", "quantity": 2, "unit": "l"})
    item_id = created.json()["id"]
    updated = client.patch(f"/api/pantry/{item_id}", json={"quantity": 0.5})
    assert updated.status_code == 200
    assert updated.json() == {"id": item_id, "name": "milk", "quantity": 0.5, "unit": "l"}
    assert client.get("/api/pantry").json() == [updated.json()]


@pytest.mark.parametrize(
    "payload",
    [{"name": None}, {"quantity": None}, {"name": ""}, {"quantity": -1}],
)
def test_update_item_rejects_invalid_payload(client, payload):
    item_id = client.post("/api/pantry", json={"name": "milk"}).json()["id"]
    assert client.patch(f"/api/pantry/{item_id}", json=payload).status_code == 422


def test_update_missing_returns_404(client):
    assert client.patch("/api/pantry/999", json={"quantity": 1}).status_code == 404


def test_list_items_sorted_by_name_case_insensitive(client):
    for name in ["eggs", "Apples", "bread"]:
        client.post("/api/pantry", json={"name": name})
    assert [i["name"] for i in client.get("/api/pantry").json()] == ["Apples", "bread", "eggs"]


def test_get_item(client):
    created = client.post("/api/pantry", json={"name": "milk", "quantity": 2, "unit": "l"}).json()
    response = client.get(f"/api/pantry/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_returns_404(client):
    assert client.get("/api/pantry/999").status_code == 404
