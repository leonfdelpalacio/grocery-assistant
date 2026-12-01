from fastapi import APIRouter, HTTPException

from grocery_assistant.pantry.models import PantryItem, PantryItemIn

router = APIRouter(tags=["pantry"])

# In-memory store until a real DB is added
_items: dict[int, PantryItem] = {}


@router.get("", response_model=list[PantryItem])
def list_items() -> list[PantryItem]:
    return list(_items.values())


@router.post("", response_model=PantryItem, status_code=201)
def add_item(item: PantryItemIn) -> PantryItem:
    new = PantryItem(id=max(_items, default=0) + 1, **item.model_dump())
    _items[new.id] = new
    return new


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if _items.pop(item_id, None) is None:
        raise HTTPException(status_code=404, detail="Item not found")
