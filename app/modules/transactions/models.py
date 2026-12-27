from enum import IntEnum

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin


class TransactionStatus(IntEnum):
    PENDING = 1
    COMPLETED = 2


class Transaction(TimestampMixin, Base):
    __tablename__ = "transaction"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(index=True)
    status: Mapped[int | None] = mapped_column(default=TransactionStatus.PENDING)
    total: Mapped[int | None] = mapped_column(default=0)

    items: Mapped[list["TransactionItem"]] = relationship(cascade="all, delete-orphan")


class TransactionItem(TimestampMixin, Base):
    __tablename__ = "transaction_item"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(index=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("transaction.id"), index=True)
    # No foreign key: items keep a snapshot, so a product can still be deleted.
    product_id: Mapped[int] = mapped_column(index=True)
    product_name: Mapped[str | None] = mapped_column(String)
    price: Mapped[int] = mapped_column(default=0)
    qty: Mapped[int] = mapped_column(default=1)
    total: Mapped[int] = mapped_column(default=0)
