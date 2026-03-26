from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List

from app.core.dependencies import get_db
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductRead
from app.schemas.base import BaseResponse

router = APIRouter()

@router.get("", response_model=BaseResponse[List[ProductRead]])
def get_products(db: Session = Depends(get_db)):
    products = db.scalars(select(Product)).all()
    return BaseResponse(data=list(products))

@router.get("/{product_id}", response_model=BaseResponse[ProductRead])
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return BaseResponse(data=product)

@router.post("", response_model=BaseResponse[ProductRead], status_code=status.HTTP_201_CREATED)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    # Check barcode exists
    existing = db.scalar(select(Product).where(Product.barcode == product_in.barcode))
    if existing:
        raise HTTPException(status_code=400, detail="Barcode already registered")
        
    product = Product(**product_in.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return BaseResponse(data=product, code=201)

@router.put("/{product_id}", response_model=BaseResponse[ProductRead])
def update_product(product_id: int, product_in: ProductUpdate, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = product_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
        
    db.commit()
    db.refresh(product)
    return BaseResponse(data=product)

@router.delete("/{product_id}", response_model=BaseResponse[None])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return BaseResponse(data=None, message="Product deleted successfully")
