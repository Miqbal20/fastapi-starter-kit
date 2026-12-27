from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError

from app.core.database import DbSession
from app.core.errors import ConflictError, NotFoundError
from app.modules.products.models import Product
from app.modules.products.repository import ProductRepository
from app.modules.products.schemas import ProductCreate, ProductUpdate
from app.shared.schemas import PageParams


class ProductService:
    def __init__(self, session: DbSession) -> None:
        self.session = session
        self.products = ProductRepository(session)

    def list_products(self, page: PageParams) -> tuple[list[Product], int]:
        return list(self.products.list(page.limit, page.offset)), self.products.count()

    def get_product(self, product_id: int) -> Product:
        product = self.products.get(product_id)
        if product is None:
            raise NotFoundError("Product not found")
        return product

    def create_product(self, data: ProductCreate) -> Product:
        self._ensure_barcode_free(data.barcode)
        product = Product(**data.model_dump())
        self.products.add(product)
        self._commit()
        return product

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        product = self.get_product(product_id)
        changes = data.model_dump(exclude_unset=True)
        if "barcode" in changes and changes["barcode"] != product.barcode:
            self._ensure_barcode_free(changes["barcode"])
        for field, value in changes.items():
            setattr(product, field, value)
        self._commit()
        return product

    def delete_product(self, product_id: int) -> None:
        self.products.delete(self.get_product(product_id))
        self.session.commit()

    def _ensure_barcode_free(self, barcode: str) -> None:
        if self.products.get_by_barcode(barcode) is not None:
            raise ConflictError("Barcode already registered")

    def _commit(self) -> None:
        # The unique constraint catches the race the lookup above cannot.
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise ConflictError("Barcode already registered") from exc


ProductServiceDep = Annotated[ProductService, Depends()]
