from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.permissions import (
    require_project_admin,
    require_project_member,
)
from schemas.project_member import (
    ProjectMemberCreate,
    ProjectMemberResponse,
)
from modules.projects import member_service

router = APIRouter(
    prefix="/projects",
    tags=["Project Members"],
)

# ==================================================
# ADD MEMBER (PROJECT ADMIN)
# ==================================================

@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_project_member(
    project_id: int,
    data: ProjectMemberCreate,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    return member_service.add_project_member(
        db,
        project_id,
        data.user_id,
        data.role,
    )

# ==================================================
# LIST MEMBERS
# ==================================================

@router.get(
    "/{project_id}/members",
    response_model=list[ProjectMemberResponse],
)
def list_project_members(
    project_id: int,
    membership=Depends(require_project_member),
    db: Session = Depends(get_db),
):
    return member_service.list_project_members(db, project_id)

# ==================================================
# REMOVE MEMBER (PROJECT ADMIN)
# ==================================================

@router.delete(
    "/{project_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_project_member(
    project_id: int,
    user_id: int,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    member_service.remove_project_member(db, project_id, user_id)