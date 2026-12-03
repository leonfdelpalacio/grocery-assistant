from sqlmodel import Field, SQLModel


class PantryItemIn(SQLModel):
    model_config = {"str_strip_whitespace": True}

    name: str = Field(min_length=1, max_length=100)
    quantity: float = Field(default=1, ge=0)
    unit: str = Field(default="unit", min_length=1, max_length=20)


class PantryItem(PantryItemIn, table=True):
    __tablename__ = "pantry_items"

    id: int | None = Field(default=None, primary_key=True)
