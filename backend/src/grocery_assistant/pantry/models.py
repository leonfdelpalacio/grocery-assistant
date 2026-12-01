from pydantic import BaseModel, Field


class PantryItemIn(BaseModel):
    name: str
    quantity: float = 1
    unit: str = "unit"


class PantryItem(PantryItemIn):
    id: int = Field(..., ge=1)
