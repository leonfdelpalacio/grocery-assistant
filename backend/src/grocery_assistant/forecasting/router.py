from collections import defaultdict
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import select

from grocery_assistant.db import SessionDep
from grocery_assistant.forecasting.baseline import estimate_restock
from grocery_assistant.purchases.models import Purchase

router = APIRouter(tags=["forecast"])


def get_today() -> date:
    return date.today()


TodayDep = Annotated[date, Depends(get_today)]


class ProductForecast(BaseModel):
    name: str
    purchase_count: int
    interval_days: float
    last_purchase: date
    next_purchase: date
    days_until: int


@router.get("", response_model=list[ProductForecast])
def forecast(session: SessionDep, today: TodayDep) -> list[ProductForecast]:
    statement = select(Purchase).order_by(Purchase.purchased_at, Purchase.id)
    by_product: dict[str, list[Purchase]] = defaultdict(list)
    for purchase in session.exec(statement):
        by_product[purchase.name.lower()].append(purchase)

    forecasts = []
    for purchases in by_product.values():
        estimate = estimate_restock(p.purchased_at for p in purchases)
        if estimate is None:
            continue
        forecasts.append(
            ProductForecast(
                name=purchases[-1].name,
                purchase_count=len(purchases),
                interval_days=estimate.interval_days,
                last_purchase=estimate.last_purchase,
                next_purchase=estimate.next_purchase,
                days_until=(estimate.next_purchase - today).days,
            )
        )
    return sorted(forecasts, key=lambda f: (f.next_purchase, f.name.lower()))
