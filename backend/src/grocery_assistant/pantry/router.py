from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from grocery_assistant.db import SessionDep
from grocery_assistant.pantry.models import PantryItem, PantryItemIn, PantryItemUpdate

router = APIRouter(tags=["pantry"])


@router.get("", response_model=list[PantryItem])
def list_items(session: SessionDep) -> list[PantryItem]:
    statement = select(PantryItem).order_by(func.lower(PantryItem.name), PantryItem.id)
    return list(session.exec(statement).all())


@router.post("", response_model=PantryItem, status_code=201)
def add_item(item: PantryItemIn, session: SessionDep) -> PantryItem:
    new = PantryItem.model_validate(item)
    session.add(new)
    session.commit()
    session.refresh(new)
    return new


def get_item_or_404(session: SessionDep, item_id: int) -> PantryItem:
    item = session.get(PantryItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.get("/{item_id}", response_model=PantryItem)
def get_item(item_id: int, session: SessionDep) -> PantryItem:
    return get_item_or_404(session, item_id)


@router.patch("/{item_id}", response_model=PantryItem)
def update_item(item_id: int, changes: PantryItemUpdate, session: SessionDep) -> PantryItem:
    item = get_item_or_404(session, item_id)
    item.sqlmodel_update(changes.model_dump(exclude_unset=True))
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, session: SessionDep) -> None:
    session.delete(get_item_or_404(session, item_id))
    session.commit()
