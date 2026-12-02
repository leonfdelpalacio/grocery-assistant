from fastapi import APIRouter, HTTPException
from sqlmodel import select

from grocery_assistant.db import SessionDep
from grocery_assistant.pantry.models import PantryItem, PantryItemIn

router = APIRouter(tags=["pantry"])


@router.get("", response_model=list[PantryItem])
def list_items(session: SessionDep) -> list[PantryItem]:
    return list(session.exec(select(PantryItem)).all())


@router.post("", response_model=PantryItem, status_code=201)
def add_item(item: PantryItemIn, session: SessionDep) -> PantryItem:
    new = PantryItem.model_validate(item)
    session.add(new)
    session.commit()
    session.refresh(new)
    return new


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, session: SessionDep) -> None:
    item = session.get(PantryItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
