from sqlalchemy.orm import Session

from core.security import verify_password, create_access_token
from models.user import User
from models.project_member import ProjectMember


# ===============================
# AUTH
# ===============================

def authenticate_user(
    db: Session,
    username: str,
    password: str,
) -> str | None:
    user = (
        db.query(User)
        .filter(User.username == username)
        .first()
    )
    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return create_access_token(subject=str(user.id))


# ===============================
# CURRENT USER INFO (/auth/me)
# ===============================

def get_current_user_info(
    db: Session,
    user: User,
):
    memberships = (
        db.query(ProjectMember)
        .filter(ProjectMember.user_id == user.id)
        .all()
    )

    return {
        "id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "projects": [
            {
                "project_id": m.project_id,
                "role": m.role,
            }
            for m in memberships
        ],
    }