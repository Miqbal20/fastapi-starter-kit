from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.products.models import Product


class ProductRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, product_id: int) -> Product | None:
        return self.session.get(Product, product_id)

    def get_by_barcode(self, barcode: str) -> Product | None:
        return self.session.scalar(select(Product).where(Product.barcode == barcode))

    def get_many(self, product_ids: set[int]) -> dict[int, Product]:
        statement = select(Product).where(Product.id.in_(product_ids))
        return {product.id: product for product in self.session.scalars(statement)}

    def list(self, limit: int, offset: int) -> Sequence[Product]:
        statement = select(Product).order_by(Product.id).limit(limit).offset(offset)
        return self.session.scalars(statement).all()

    def count(self) -> int:
        return self.session.scalar(select(func.count()).select_from(Product)) or 0

    def add(self, product: Product) -> None:
        self.session.add(product)

    def delete(self, product: Product) -> None:
        self.session.delete(product)
