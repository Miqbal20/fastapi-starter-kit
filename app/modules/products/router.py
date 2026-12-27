from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import require_permission
from app.core.permissions import Permission
from app.modules.products.schemas import ProductCreate, ProductRead, ProductUpdate
from app.modules.products.service import ProductServiceDep
from app.shared.schemas import BaseResponse, PageParams, page_params

router = APIRouter(prefix="/products", tags=["Products"])


@router.get(
    "",
    response_model=BaseResponse[list[ProductRead]],
    dependencies=[require_permission(Permission.PRODUCT_VIEW)],
)
def get_products(service: ProductServiceDep, page: Annotated[PageParams, Depends(page_params)]):
    products, total = service.list_products(page)
    return BaseResponse(data=products, meta=page.meta(total))


@router.get(
    "/{product_id}",
    response_model=BaseResponse[ProductRead],
    dependencies=[require_permission(Permission.PRODUCT_VIEW)],
)
def get_product(product_id: int, service: ProductServiceDep):
    return BaseResponse(data=service.get_product(product_id))


@router.post(
    "",
    response_model=BaseResponse[ProductRead],
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_permission(Permission.PRODUCT_CREATE)],
)
def create_product(product_in: ProductCreate, service: ProductServiceDep):
    return BaseResponse(data=service.create_product(product_in), code=201)


@router.put(
    "/{product_id}",
    response_model=BaseResponse[ProductRead],
    dependencies=[require_permission(Permission.PRODUCT_UPDATE)],
)
def update_product(product_id: int, product_in: ProductUpdate, service: ProductServiceDep):
    return BaseResponse(data=service.update_product(product_id, product_in))


@router.delete(
    "/{product_id}",
    response_model=BaseResponse[None],
    dependencies=[require_permission(Permission.PRODUCT_DELETE)],
)
def delete_product(product_id: int, service: ProductServiceDep):
    service.delete_product(product_id)
    return BaseResponse(message="Product deleted successfully")
