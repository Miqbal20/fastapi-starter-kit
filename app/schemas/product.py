from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime

class ProductBase(BaseModel):
    barcode: str = Field(..., description="Product barcode")
    name: str = Field(..., description="Product name")
    price: int = Field(0, description="Product price")
    is_active: int = Field(1, description="Product status (1=active, 0=inactive)")

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    barcode: Optional[str] = None
    name: Optional[str] = None
    price: Optional[int] = None
    is_active: Optional[int] = None

class ProductRead(ProductBase):
    id: int
    created_at: datetime
    modified_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
