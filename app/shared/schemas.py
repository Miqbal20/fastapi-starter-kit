from typing import Annotated, Any, Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel, ConfigDict

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

T = TypeVar("T")


class BaseResponse(BaseModel, Generic[T]):  # noqa: UP046 (3.11)
    success: bool = True
    code: int = 200
    message: str = "Success"
    data: T | None = None
    meta: dict[str, Any] | None = None


class RequestModel(BaseModel):
    """Base for request bodies: unknown fields are rejected."""

    model_config = ConfigDict(extra="forbid")


class PageParams(BaseModel):
    limit: int = DEFAULT_PAGE_SIZE
    offset: int = 0

    def meta(self, total: int) -> dict[str, int]:
        return {"limit": self.limit, "offset": self.offset, "total": total}


def page_params(
    limit: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PageParams:
    return PageParams(limit=limit, offset=offset)
