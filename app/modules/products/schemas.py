from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.shared.schemas import RequestModel

MAX_PRICE = 2_000_000_000


class ProductCreate(RequestModel):
    barcode: str = Field(min_length=1, max_length=64, description="Product barcode")
    name: str = Field(min_length=1, max_length=255, description="Product name")
    price: int = Field(0, ge=0, le=MAX_PRICE, description="Product price")
    is_active: Literal[0, 1] = Field(1, description="1=active, 0=inactive")


class ProductUpdate(RequestModel):
    barcode: str | None = Field(None, min_length=1, max_length=64)
    name: str | None = Field(None, min_length=1, max_length=255)
    price: int | None = Field(None, ge=0, le=MAX_PRICE)
    is_active: Literal[0, 1] | None = None

    @field_validator("*", mode="before")
    @classmethod
    def reject_explicit_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("may be omitted but not null")
        return value


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    barcode: str | None
    name: str
    price: int
    is_active: int
    created_at: datetime
    modified_at: datetime | None = None
