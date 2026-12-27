from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from app.api.deps import CurrentUser, require_permission
from app.core.permissions import Permission
from app.modules.transactions.schemas import (
    TransactionCreate,
    TransactionCreated,
    TransactionRead,
)
from app.modules.transactions.service import TransactionServiceDep
from app.modules.users.models import User
from app.shared.schemas import BaseResponse, PageParams, page_params

router = APIRouter(prefix="/transactions", tags=["Transactions"])

Viewer = Annotated[User, require_permission(Permission.TRANSACTION_VIEW_OWN)]
Creator = Annotated[User, require_permission(Permission.TRANSACTION_CREATE)]


def _owner_scope(user: CurrentUser) -> int | None:
    """None means every user's transactions."""
    return None if Permission.TRANSACTION_VIEW_ANY in user.permissions else user.id


@router.get("", response_model=BaseResponse[list[TransactionRead]])
def get_transactions(
    user: Viewer,
    service: TransactionServiceDep,
    page: Annotated[PageParams, Depends(page_params)],
):
    transactions, total = service.list_transactions(_owner_scope(user), page)
    return BaseResponse(data=transactions, meta=page.meta(total))


@router.get("/{transaction_id}", response_model=BaseResponse[TransactionRead])
def get_transaction(transaction_id: int, user: Viewer, service: TransactionServiceDep):
    return BaseResponse(data=service.get_transaction(transaction_id, _owner_scope(user)))


@router.post(
    "",
    response_model=BaseResponse[TransactionCreated],
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    transaction_in: TransactionCreate,
    request: Request,
    user: Creator,
    service: TransactionServiceDep,
):
    transaction = service.create_transaction(user.id, transaction_in)
    url = request.app.url_path_for("get_transaction", transaction_id=transaction.id)
    return BaseResponse(code=201, data=TransactionCreated(id=transaction.id, url=str(url)))
