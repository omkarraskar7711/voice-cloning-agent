"""
Shared / generic response schemas.
"""

from typing import Generic, TypeVar, List
from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    total: int
    page: int
    page_size: int
    items: List[T]


class MessageResponse(BaseModel):
    message: str
    success: bool = True
