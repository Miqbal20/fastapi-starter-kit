from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.shared.schemas import RequestModel


class TransactionItemCreate(RequestModel):
    product_id: int
    qty: int = Field(1, gt=0, le=10_000)


class TransactionCreate(RequestModel):
    items: list[TransactionItemCreate] = Field(min_length=1, max_length=100)


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: int
    total: int
    created_at: datetime
    modified_at: datetime | None = None


class TransactionCreated(BaseModel):
    id: int
    url: str
