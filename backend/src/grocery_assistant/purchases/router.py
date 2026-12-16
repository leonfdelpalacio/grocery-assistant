from datetime import date

from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from grocery_assistant.db import SessionDep
from grocery_assistant.purchases.models import Purchase, PurchaseIn

router = APIRouter(tags=["purchases"])


@router.get("", response_model=list[Purchase])
def list_purchases(
    session: SessionDep,
    name: str | None = None,
    since: date | None = None,
    until: date | None = None,
) -> list[Purchase]:
    if since and until and since > until:
        raise HTTPException(status_code=422, detail="'since' must not be after 'until'")

    statement = select(Purchase)
    if name:
        statement = statement.where(func.lower(Purchase.name) == name.strip().lower())
    if since:
        statement = statement.where(Purchase.purchased_at >= since)
    if until:
        statement = statement.where(Purchase.purchased_at <= until)
    statement = statement.order_by(Purchase.purchased_at.desc(), Purchase.id.desc())
    return list(session.exec(statement).all())


@router.post("", response_model=Purchase, status_code=201)
def add_purchase(purchase: PurchaseIn, session: SessionDep) -> Purchase:
    new = Purchase.model_validate(purchase)
    session.add(new)
    session.commit()
    session.refresh(new)
    return new
