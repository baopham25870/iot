from pydantic import BaseModel
from datetime import datetime
from typing import List
from core.enums import ProjectRole


class UserProjectRole(BaseModel):
    project_id: int
    role: ProjectRole

    model_config = {
        "from_attributes": True
    }

class UserMeResponse(BaseModel):
    id: int
    username: str
    full_name: str | None
    is_active: bool
    created_at: datetime
    projects: List[UserProjectRole]

    class Config:
        from_attributes = True