from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencies import get_current_user
from core.permissions import (
    require_project_admin,
    require_project_member,
    require_global_admin,
)
from models.user import User
from schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectDetailResponse,
    ProjectListQueryParams,
)
from modules.projects import service
from schemas.common import ListResponse

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)

# ==================================================
# LIST PROJECTS OF CURRENT USER
# ==================================================

@router.get("", response_model=ListResponse[ProjectResponse])
def list_my_projects(
    params: ProjectListQueryParams = Depends(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.get_user_projects(db, current_user, params)

# ==================================================
# GET PROJECT DETAIL
# ==================================================

@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project_detail(
    project_id: int,
    membership=Depends(require_project_member),
    db: Session = Depends(get_db),
):
    project = service.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

# ==================================================
# CREATE PROJECT (GLOBAL ADMIN)
# ==================================================

@router.post("", response_model=ProjectResponse, status_code=201)
def create_project(
    data: ProjectCreate,
    current_user: User = Depends(require_global_admin),
    db: Session = Depends(get_db),
):
    return service.create_project(db, data, current_user)

# ==================================================
# UPDATE PROJECT (PROJECT ADMIN)
# ==================================================

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    data: ProjectUpdate,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    project = service.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return service.update_project(db, project, data)