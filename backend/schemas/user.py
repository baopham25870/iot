from pydantic import BaseModel
from datetime import datetime
from typing import Optional

from schemas.common import ListQueryParams


class UserResponse(BaseModel):
    id: int
    username: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserListQueryParams(ListQueryParams):
    is_active: Optional[bool] = None