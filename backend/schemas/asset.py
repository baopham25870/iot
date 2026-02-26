from pydantic import BaseModel
from datetime import datetime
from typing import Optional

from core.enums import AssetCategory, AssetModel, AssetStatus, AssetRelation
from schemas.common import ListQueryParams
from typing import Optional
from core.enums import AssetStatus, AssetCategory, AssetModel

class AssetBase(BaseModel):
    asset_category: AssetCategory
    asset_model: AssetModel
    asset_code: str
    asset_name: Optional[str] = None
    status: AssetStatus = AssetStatus.active
    location_id: Optional[int] = None


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    asset_name: Optional[str] = None
    status: Optional[AssetStatus] = None
    location_id: Optional[int] = None


class AssetResponse(AssetBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AssetRelationCreate(BaseModel):
    parent_asset_id: int
    child_asset_id: int
    relation_type: AssetRelation


class AssetRelationResponse(BaseModel):
    id: int
    parent_asset_id: int
    child_asset_id: int
    relation_type: AssetRelation
    created_at: datetime

    class Config:
        from_attributes = True

class AssetListQueryParams(ListQueryParams):
    status: Optional[AssetStatus] = None
    asset_category: Optional[AssetCategory] = None
    asset_model: Optional[AssetModel] = None
    location_id: Optional[int] = None