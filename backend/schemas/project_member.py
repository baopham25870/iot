from pydantic import BaseModel
from datetime import datetime
from core.enums import ProjectRole


class ProjectMemberCreate(BaseModel):
    user_id: int
    role: ProjectRole


class ProjectMemberResponse(BaseModel):
    project_id: int
    user_id: int
    role: ProjectRole
    joined_at: datetime

    class Config:
        from_attributes = True