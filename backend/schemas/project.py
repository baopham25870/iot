from pydantic import BaseModel
from datetime import datetime
from typing import List

from core.enums import ProjectRole
from schemas.common import ListQueryParams
from typing import Optional

class ProjectBase(BaseModel):
    code: str
    name: str
    description: str | None = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class ProjectResponse(ProjectBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectMemberResponse(BaseModel):
    user_id: int
    role: ProjectRole

    class Config:
        from_attributes = True


class ProjectDetailResponse(ProjectResponse):
    members: List[ProjectMemberResponse]

class ProjectListQueryParams(ListQueryParams):
    is_active: Optional[bool] = None