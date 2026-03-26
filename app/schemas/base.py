from pydantic import BaseModel, ConfigDict
from typing import Generic, TypeVar, Optional, Any

T = TypeVar('T')

class BaseResponse(BaseModel, Generic[T]):
    success: bool = True
    code: int = 200
    message: str = "Success"
    data: Optional[T] = None
    meta: Optional[dict[str, Any]] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "code": 200,
                "message": "Success",
                "data": None,
                "meta": None
            }
        }
    )
