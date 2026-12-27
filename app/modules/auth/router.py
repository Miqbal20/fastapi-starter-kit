from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import CurrentUser
from app.core.context import Client
from app.modules.auth.schemas import RefreshRequest, RegisterRequest, TokenPair
from app.modules.auth.service import AuthServiceDep
from app.modules.users.schemas import CurrentUserRead, UserRead
from app.shared.schemas import BaseResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register", response_model=BaseResponse[UserRead], status_code=status.HTTP_201_CREATED
)
def register(body: RegisterRequest, service: AuthServiceDep, client: Client):
    return BaseResponse(data=service.register(body, client), code=201)


@router.post("/login", response_model=TokenPair)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthServiceDep,
    client: Client,
    response: Response,
):
    """OAuth2 password form: put the email in `username`."""
    response.headers["Cache-Control"] = "no-store"
    return service.login(form.username, form.password, client)


@router.post("/refresh", response_model=TokenPair)
def refresh(body: RefreshRequest, service: AuthServiceDep, client: Client, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return service.refresh(body.refresh_token, client)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(body: RefreshRequest, service: AuthServiceDep, client: Client) -> None:
    service.logout(body.refresh_token, client)


@router.get("/me", response_model=BaseResponse[CurrentUserRead])
def me(user: CurrentUser):
    data = CurrentUserRead.model_validate(
        {
            "id": user.id,
            "email": user.email,
            "is_active": user.is_active,
            "role_names": user.role_names,
            "created_at": user.created_at,
            "permissions": sorted(user.permissions),
        }
    )
    return BaseResponse(data=data)
