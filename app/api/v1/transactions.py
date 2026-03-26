from fastapi import APIRouter, Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Dict

from app.core.dependencies import get_db
from app.models.transaction import Transaction
from app.models.transaction_item import TransactionItem
from app.models.product import Product
from app.schemas.transaction import TransactionCreate, TransactionRead
from app.schemas.base import BaseResponse

router = APIRouter()

@router.get("", response_model=BaseResponse[List[TransactionRead]])
def get_transactions(user_id: int = Header(0, alias='X-Consumer-ID'), db: Session = Depends(get_db)):
    if user_id == 0:
        raise HTTPException(403, detail='Access denied (missing X-Consumer-ID)')
        
    transactions = db.scalars(select(Transaction).where(Transaction.user_id == user_id)).all()
    return BaseResponse(data=list(transactions))

@router.get("/{transaction_id}", response_model=BaseResponse[TransactionRead])
def get_transaction(transaction_id: int, user_id: int = Header(0, alias='X-Consumer-ID'), db: Session = Depends(get_db)):
    if user_id == 0:
        raise HTTPException(403, detail='Access denied')
        
    transaction = db.get(Transaction, transaction_id)
    if not transaction or transaction.user_id != user_id:
        raise HTTPException(status_code=404, detail="Transaction not found")
        
    return BaseResponse(data=transaction)

@router.post("", response_model=BaseResponse[Dict[str, str|int]], status_code=status.HTTP_201_CREATED)
def create_transaction(transaction_in: TransactionCreate, user_id: int = Header(0, alias='X-Consumer-ID'), db: Session = Depends(get_db)):
    if user_id == 0:
        raise HTTPException(403, detail='Access denied')

    # Basic transaction logic mapping items to products
    total_price = 0
    tx_items = []
    
    for item_in in transaction_in.items:
        product = db.get(Product, item_in.product_id)
        if not product or not product.is_active:
            raise HTTPException(400, detail=f"Product {item_in.product_id} not found or inactive")
            
        item_total = product.price * item_in.qty
        total_price += item_total
        
        tx_item = TransactionItem(
            user_id=user_id,
            product_id=product.id,
            product_name=product.name,
            price=product.price,
            qty=item_in.qty,
            total=item_total
        )
        tx_items.append(tx_item)

    # Create transaction
    transaction = Transaction(user_id=user_id, status=1, total=total_price)
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    # Assign transaction ID to items
    for item in tx_items:
        item.transaction_id = transaction.id
        db.add(item)
    db.commit()

    return BaseResponse(
        code=201,
        data={
            'id': transaction.id,
            'url': f'/api/v1/transactions/{transaction.id}'
        }
    )
