import sys
from pathlib import Path

# add project root to path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import models  # IMPORTANT: load all ORM models

from sqlalchemy.orm import Session

from core.database import SessionLocal
from core.enums import ProjectRole
from models.user import User
from models.project import Project
from models.project_member import ProjectMember


def seed_project(
    *,
    project_code: str,
    project_name: str,
    project_description: str | None,
    owner_username: str,
    owner_role: ProjectRole,
):
    db: Session = SessionLocal()
    try:
        # 1️⃣ find user
        user = (
            db.query(User)
            .filter(User.username == owner_username)
            .first()
        )
        if not user:
            raise RuntimeError(f"User '{owner_username}' not found")

        # 2️⃣ check project exists
        project = (
            db.query(Project)
            .filter(Project.code == project_code)
            .first()
        )

        if project:
            print(f"Project '{project_code}' already exists (id={project.id})")
        else:
            project = Project(
                code=project_code,
                name=project_name,
                description=project_description,
                is_active=True,
            )
            db.add(project)
            db.flush()  # get project.id
            print(f"Created project '{project_code}' (id={project.id})")

        # 3️⃣ check membership
        membership = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project.id,
                ProjectMember.user_id == user.id,
            )
            .first()
        )

        if membership:
            print(
                f"User '{user.username}' already member "
                f"(role={membership.role})"
            )
        else:
            membership = ProjectMember(
                project_id=project.id,
                user_id=user.id,
                role=owner_role,
            )
            db.add(membership)
            print(
                f"Added user '{user.username}' "
                f"as {owner_role.value}"
            )

        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    seed_project(
        project_code="P001",
        project_name="Demo IoT Project",
        project_description="Seed project for API testing",
        owner_username="admin",
        owner_role=ProjectRole.project_admin,
    )