from pydantic import BaseModel, Field
from typing import Optional, Literal
from core.enums import AssetStatus, AssetCategory, AssetModel
from typing import Generic, TypeVar, List

class PaginationParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)


class SortParams(BaseModel):
    sort_by: Optional[str] = None
    sort_order: Literal["asc", "desc"] = "desc"


class SearchParams(BaseModel):
    keyword: Optional[str] = None


class ListQueryParams(BaseModel):
    page: int = 1
    page_size: int = 20
    keyword: str | None = None
    sort_by: str | None = None
    sort_order: str | None = "asc"

class AssetFilterParams:
    status: Optional[AssetStatus] = None
    asset_category: Optional[AssetCategory] = None
    asset_model: Optional[AssetModel] = None
    location_id: Optional[int] = None

T = TypeVar("T")

class ListResponse(BaseModel, Generic[T]):
    items: List[T]
    page: int
    page_size: int
    total: int