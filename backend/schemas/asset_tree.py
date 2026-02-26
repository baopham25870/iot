from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from core.enums import AssetCategory, AssetModel, AssetStatus


class AssetTreeCamera(BaseModel):
    id: int
    asset_code: str
    asset_name: Optional[str]
    asset_model: AssetModel
    status: AssetStatus
    location_id: Optional[int]
    last_seen: Optional[datetime]

    class Config:
        from_attributes = True


class AssetTreeBox(BaseModel):
    id: int
    asset_code: str
    asset_name: Optional[str]
    asset_model: AssetModel
    status: AssetStatus
    location_id: Optional[int]
    last_seen: Optional[datetime]

    cameras: List[AssetTreeCamera]

    class Config:
        from_attributes = True