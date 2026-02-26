from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

from core.enums import AssetStatus


class HeartbeatIn(BaseModel):
    asset_code: str = Field(..., description="Unique asset code")
    status: AssetStatus
    timestamp: datetime
    img_link: Optional[str] = None


class HeartbeatOut(BaseModel):
    ok: bool = True
    server_time: datetime