from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from datetime import datetime

class TransactionItemCreate(BaseModel):
    product_id: int
    qty: int = Field(1, gt=0)

class TransactionItemRead(BaseModel):
    id: int
    product_id: int
    product_name: Optional[str] = None
    price: int
    qty: int
    total: int

    model_config = ConfigDict(from_attributes=True)

class TransactionCreate(BaseModel):
    items: List[TransactionItemCreate]

class TransactionRead(BaseModel):
    id: int
    user_id: int
    status: int
    total: int
    created_at: datetime
    modified_at: Optional[datetime] = None
    
    # In a real app we might include items here if joined, but keeping it simple based on legacy
    # items: List[TransactionItemRead] = []

    model_config = ConfigDict(from_attributes=True)
