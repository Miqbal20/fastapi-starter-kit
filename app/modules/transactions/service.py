from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.core.errors import BadRequestError, NotFoundError
from app.modules.products.repository import ProductRepository
from app.modules.transactions.models import Transaction, TransactionItem
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import TransactionCreate
from app.shared.schemas import PageParams

MAX_TOTAL = 2_147_483_647  # largest value of the INTEGER column


class TransactionService:
    def __init__(self, session: DbSession) -> None:
        self.session = session
        self.transactions = TransactionRepository(session)
        self.products = ProductRepository(session)

    def list_transactions(
        self, user_id: int | None, page: PageParams
    ) -> tuple[list[Transaction], int]:
        transactions = self.transactions.list(user_id, page.limit, page.offset)
        return list(transactions), self.transactions.count(user_id)

    def get_transaction(self, transaction_id: int, user_id: int | None) -> Transaction:
        transaction = self.transactions.get(transaction_id, user_id)
        if transaction is None:
            raise NotFoundError("Transaction not found")
        return transaction

    def create_transaction(self, user_id: int, data: TransactionCreate) -> Transaction:
        products = self.products.get_many({item.product_id for item in data.items})
        items: list[TransactionItem] = []
        for line in data.items:
            product = products.get(line.product_id)
            if product is None or not product.is_active:
                raise BadRequestError(f"Product {line.product_id} not found or inactive")
            items.append(
                TransactionItem(
                    user_id=user_id,
                    product_id=product.id,
                    product_name=product.name,
                    price=product.price,
                    qty=line.qty,
                    total=product.price * line.qty,
                )
            )

        total = sum(item.total for item in items)
        if total > MAX_TOTAL:
            raise BadRequestError("Transaction total is too large")

        # Header and items are saved in one commit: all or nothing.
        transaction = Transaction(user_id=user_id, total=total, items=items)
        self.transactions.add(transaction)
        self.session.commit()
        return transaction


TransactionServiceDep = Annotated[TransactionService, Depends()]
