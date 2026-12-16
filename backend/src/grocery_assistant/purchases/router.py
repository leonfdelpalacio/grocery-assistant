from fastapi import APIRouter
from sqlmodel import select

from grocery_assistant.db import SessionDep
from grocery_assistant.purchases.models import Purchase, PurchaseIn

router = APIRouter(tags=["purchases"])


@router.get("", response_model=list[Purchase])
def list_purchases(session: SessionDep) -> list[Purchase]:
    statement = select(Purchase).order_by(Purchase.purchased_at.desc(), Purchase.id.desc())
    return list(session.exec(statement).all())


@router.post("", response_model=Purchase, status_code=201)
def add_purchase(purchase: PurchaseIn, session: SessionDep) -> Purchase:
    new = Purchase.model_validate(purchase)
    session.add(new)
    session.commit()
    session.refresh(new)
    return new
