from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.project import Project
from models.project_member import ProjectMember
from models.user import User
from core.enums import ProjectRole


def add_project_member(
    db: Session,
    project_id: int,
    user_id: int,
    role: ProjectRole,
) -> ProjectMember:
    # check project
    if not db.get(Project, project_id):
        raise HTTPException(status_code=404, detail="Project not found")

    # check user
    if not db.get(User, user_id):
        raise HTTPException(status_code=404, detail="User not found")

    exists = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        .first()
    )
    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already member of project",
        )

    member = ProjectMember(
        project_id=project_id,
        user_id=user_id,
        role=role,
    )

    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def list_project_members(
    db: Session,
    project_id: int,
):
    return (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id)
        .all()
    )


def remove_project_member(
    db: Session,
    project_id: int,
    user_id: int,
):
    member = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        .first()
    )

    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    db.delete(member)
    db.commit()