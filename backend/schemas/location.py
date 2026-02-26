from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from schemas.common import ListQueryParams


# ===============================
# BASE
# ===============================

class LocationBase(BaseModel):
    code: Optional[str] = None
    name: str
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# ===============================
# CREATE / UPDATE
# ===============================

class LocationCreate(LocationBase):
    """
    Tạo location mới
    """
    pass


class LocationUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# ===============================
# RESPONSE
# ===============================

class LocationResponse(LocationBase):
    id: int
    project_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ===============================
# LIST QUERY PARAMS
# ===============================

class LocationListQueryParams(ListQueryParams):
    """
    Kế thừa filter dùng chung:
    - keyword
    - page / page_size
    - sort_by / sort_order

    Có thể mở rộng sau nếu cần:
    - city
    - province
    - is_active
    """
    pass