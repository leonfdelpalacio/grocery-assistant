from datetime import date

import pytest

from grocery_assistant.forecasting.router import get_today
from grocery_assistant.main import app


@pytest.fixture(autouse=True)
def fixed_today():
    app.dependency_overrides[get_today] = lambda: date(2026, 12, 20)
    yield
    app.dependency_overrides.pop(get_today, None)


def buy(client, name, day):
    client.post("/api/purchases", json={"name": name, "quantity": 1, "purchased_at": day})


def test_forecast_empty_without_history(client):
    assert client.get("/api/forecast").json() == []


def test_forecast_per_product_sorted_by_next_purchase(client):
    for day in ["2026-12-01", "2026-12-08", "2026-12-15"]:
        buy(client, "milk", day)
    for day in ["2026-11-20", "2026-12-04"]:
        buy(client, "Eggs", day)
    buy(client, "bread", "2026-12-19")

    assert client.get("/api/forecast").json() == [
        {
            "name": "Eggs",
            "purchase_count": 2,
            "interval_days": 14,
            "last_purchase": "2026-12-04",
            "next_purchase": "2026-12-18",
            "days_until": -2,
        },
        {
            "name": "milk",
            "purchase_count": 3,
            "interval_days": 7,
            "last_purchase": "2026-12-15",
            "next_purchase": "2026-12-22",
            "days_until": 2,
        },
    ]


def test_forecast_groups_names_case_insensitively(client):
    buy(client, "milk", "2026-12-01")
    buy(client, "Milk", "2026-12-08")
    [forecast] = client.get("/api/forecast").json()
    assert forecast["name"] == "Milk"
    assert forecast["purchase_count"] == 2
