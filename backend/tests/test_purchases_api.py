import pytest


def test_create_purchase(client):
    response = client.post(
        "/api/purchases",
        json={
            "name": " milk ",
            "quantity": 2,
            "unit": "l",
            "price": "1.95",
            "purchased_at": "2026-12-01",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "milk"
    assert body["price"] == "1.95"
    assert body["purchased_at"] == "2026-12-01"


def test_list_purchases_newest_first(client):
    for day in ["2026-12-01", "2026-12-10", "2026-12-05"]:
        client.post("/api/purchases", json={"name": "milk", "quantity": 1, "purchased_at": day})
    dates = [p["purchased_at"] for p in client.get("/api/purchases").json()]
    assert dates == ["2026-12-10", "2026-12-05", "2026-12-01"]


def test_create_purchase_rejects_invalid_payload(client):
    assert client.post("/api/purchases", json={"name": "milk", "quantity": 0}).status_code == 422
    assert client.get("/api/purchases").json() == []


@pytest.fixture
def history(client):
    for name, day in [
        ("milk", "2026-11-20"),
        ("Milk", "2026-12-01"),
        ("eggs", "2026-12-03"),
        ("milk", "2026-12-12"),
    ]:
        client.post("/api/purchases", json={"name": name, "quantity": 1, "purchased_at": day})


def _dates(client, params):
    return [p["purchased_at"] for p in client.get("/api/purchases", params=params).json()]


@pytest.mark.usefixtures("history")
@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({"name": "MILK"}, ["2026-12-12", "2026-12-01", "2026-11-20"]),
        ({"since": "2026-12-01"}, ["2026-12-12", "2026-12-03", "2026-12-01"]),
        ({"until": "2026-12-01"}, ["2026-12-01", "2026-11-20"]),
        ({"name": "milk", "since": "2026-12-01", "until": "2026-12-10"}, ["2026-12-01"]),
        ({"name": "bread"}, []),
    ],
)
def test_filter_purchases(client, params, expected):
    assert _dates(client, params) == expected


def test_filter_rejects_inverted_range(client):
    response = client.get("/api/purchases", params={"since": "2026-12-10", "until": "2026-12-01"})
    assert response.status_code == 422
