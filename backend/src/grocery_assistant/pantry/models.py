from sqlmodel import Field, SQLModel


class PantryItemIn(SQLModel):
    name: str
    quantity: float = 1
    unit: str = "unit"


class PantryItem(PantryItemIn, table=True):
    __tablename__ = "pantry_items"

    id: int | None = Field(default=None, primary_key=True)
