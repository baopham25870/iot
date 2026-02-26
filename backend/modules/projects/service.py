from sqlalchemy.orm import Session
from sqlalchemy import func

from models.project import Project
from models.project_member import ProjectMember
from models.user import User
from core.enums import ProjectRole
from schemas.common import ListResponse
from schemas.project import ProjectListQueryParams


# ==================================================
# QUERY
# ==================================================

def get_user_projects(
    db: Session,
    user: User,
    params: ProjectListQueryParams,
):
    base_query = (
        db.query(Project)
        .join(ProjectMember)
        .filter(ProjectMember.user_id == user.id)
    )

    total = base_query.with_entities(func.count()).scalar()

    items = (
        base_query
        .offset((params.page - 1) * params.page_size)
        .limit(params.page_size)
        .all()
    )

    return ListResponse(
        items=items,
        page=params.page,
        page_size=params.page_size,
        total=total,
    )


def get_project_by_id(
    db: Session,
    project_id: int,
) -> Project | None:
    return db.get(Project, project_id)


# ==================================================
# COMMAND
# ==================================================

def create_project(
    db: Session,
    data,
    created_by: User,
) -> Project:
    project = Project(
        code=data.code,
        name=data.name,
        description=data.description,
        is_active=True,
    )
    db.add(project)
    db.flush()  # get project.id

    # creator becomes project_admin
    db.add(
        ProjectMember(
            project_id=project.id,
            user_id=created_by.id,
            role=ProjectRole.project_admin,
        )
    )

    db.commit()
    db.refresh(project)
    return project


def update_project(
    db: Session,
    project: Project,
    data,
) -> Project:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project