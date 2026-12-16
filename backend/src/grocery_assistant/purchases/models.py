from datetime import date
from decimal import Decimal

from sqlmodel import Field, SQLModel


class PurchaseIn(SQLModel):
    model_config = {"str_strip_whitespace": True}

    name: str = Field(min_length=1, max_length=100, index=True)
    quantity: float = Field(gt=0)
    unit: str = Field(default="unit", min_length=1, max_length=20)
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    purchased_at: date = Field(default_factory=date.today, index=True)


class Purchase(PurchaseIn, table=True):
    __tablename__ = "purchases"

    id: int | None = Field(default=None, primary_key=True)
