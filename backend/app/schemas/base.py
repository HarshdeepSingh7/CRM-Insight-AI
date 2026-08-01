from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class MetaResponse(BaseModel):
    """Holds operational metrics, error details, or pagination indices."""
    code: Optional[str] = Field(default=None, description="System error code mapping.")
    details: Optional[Any] = Field(default=None, description="Detailed error attributes.")
    pagination: Optional[dict] = Field(default=None, description="Cursor or page-based offsets.")


class ApiResponse(BaseModel, Generic[T]):
    """Standard generic JSON API response envelope."""
    success: bool = Field(..., description="Flags operation status.")
    data: Optional[T] = Field(default=None, description="The payload body returned.")
    message: str = Field(default="", description="Human readable description.")
    meta: Optional[MetaResponse] = Field(default=None, description="Extra transaction properties.")
