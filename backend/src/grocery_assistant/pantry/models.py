from pydantic import field_validator
from sqlmodel import Field, SQLModel


class PantryItemIn(SQLModel):
    model_config = {"str_strip_whitespace": True}

    name: str = Field(min_length=1, max_length=100)
    quantity: float = Field(default=1, ge=0)
    unit: str = Field(default="unit", min_length=1, max_length=20)


class PantryItem(PantryItemIn, table=True):
    __tablename__ = "pantry_items"

    id: int | None = Field(default=None, primary_key=True)


class PantryItemUpdate(SQLModel):
    model_config = {"str_strip_whitespace": True}

    name: str | None = Field(default=None, min_length=1, max_length=100)
    quantity: float | None = Field(default=None, ge=0)
    unit: str | None = Field(default=None, min_length=1, max_length=20)

    @field_validator("*")
    @classmethod
    def reject_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("must not be null")
        return value
