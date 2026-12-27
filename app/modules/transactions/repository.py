from collections.abc import Sequence
from typing import Any, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.modules.transactions.models import Transaction

Statement = TypeVar("Statement", bound=Select[Any])


class TransactionRepository:
    """Reads are scoped to an owner; pass None only for callers allowed to see everything."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, transaction_id: int, user_id: int | None) -> Transaction | None:
        statement = select(Transaction).where(Transaction.id == transaction_id)
        return self.session.scalar(self._scope(statement, user_id))

    def list(self, user_id: int | None, limit: int, offset: int) -> Sequence[Transaction]:
        statement = select(Transaction).order_by(Transaction.id).limit(limit).offset(offset)
        return self.session.scalars(self._scope(statement, user_id)).all()

    def count(self, user_id: int | None) -> int:
        statement = select(func.count()).select_from(Transaction)
        return self.session.scalar(self._scope(statement, user_id)) or 0

    def add(self, transaction: Transaction) -> None:
        self.session.add(transaction)

    @staticmethod
    def _scope(statement: Statement, user_id: int | None) -> Statement:
        return statement if user_id is None else statement.where(Transaction.user_id == user_id)
