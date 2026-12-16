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
