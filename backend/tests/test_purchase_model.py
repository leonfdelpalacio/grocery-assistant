from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from grocery_assistant.purchases.models import Purchase, PurchaseIn


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_purchase_round_trip(session):
    purchase = Purchase(
        name="milk", quantity=2, unit="l", price=Decimal("1.95"), purchased_at=date(2026, 12, 1)
    )
    session.add(purchase)
    session.commit()
    session.refresh(purchase)

    stored = session.get(Purchase, purchase.id)
    assert stored.price == Decimal("1.95")
    assert stored.purchased_at == date(2026, 12, 1)


def test_purchased_at_defaults_to_today():
    assert PurchaseIn(name="milk", quantity=1).purchased_at == date.today()


@pytest.mark.parametrize(
    "fields",
    [
        {"name": "", "quantity": 1},
        {"name": "milk", "quantity": 0},
        {"name": "milk", "quantity": 1, "price": -1},
        {"name": "milk", "quantity": 1, "price": "1.999"},
    ],
)
def test_invalid_purchase_rejected(fields):
    with pytest.raises(ValidationError):
        PurchaseIn(**fields)
