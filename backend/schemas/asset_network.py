from pydantic import BaseModel, IPvAnyAddress
from typing import List, Optional
from datetime import datetime


class AssetNetworkBase(BaseModel):
    ip_address: IPvAnyAddress
    netmask: Optional[IPvAnyAddress] = None
    gateway: Optional[IPvAnyAddress] = None
    dns: Optional[List[IPvAnyAddress]] = None
    ntp: Optional[List[str]] = None
    username: Optional[str] = None
    password: Optional[str] = None


class AssetNetworkCreate(AssetNetworkBase):
    pass


class AssetNetworkUpdate(BaseModel):
    ip_address: Optional[IPvAnyAddress] = None
    netmask: Optional[IPvAnyAddress] = None
    gateway: Optional[IPvAnyAddress] = None
    dns: Optional[List[IPvAnyAddress]] = None
    ntp: Optional[List[str]] = None
    username: Optional[str] = None
    password: Optional[str] = None


class AssetNetworkResponse(AssetNetworkBase):
    id: int
    asset_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True