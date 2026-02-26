from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from schemas.common import ListQueryParams


# ===============================
# BASE
# ===============================

class UserBase(BaseModel):
    username: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===============================
# LIST QUERY PARAMS
# ===============================

class UserListQueryParams(ListQueryParams):
    pass