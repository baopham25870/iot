from sqlalchemy.orm import Session
from sqlalchemy import func

from models.user import User
from schemas.user_admin import (
    UserCreate,
    UserUpdate,
    UserListQueryParams,
)
from schemas.common import ListResponse
from core.security import hash_password
from core.query_builder import (
    apply_search,
    apply_sort,
    apply_pagination,
)

# ===============================
# QUERY
# ===============================

def list_users(
    db: Session,
    params: UserListQueryParams,
):

    base_query = db.query(User)

    # 🔍 search
    base_query = apply_search(
        base_query,
        params.keyword,
        fields=[
            User.username,
            User.full_name,
        ],
    )

    # 🔢 total count (BEFORE pagination)
    total = base_query.with_entities(func.count()).scalar()

    # ↕ sort
    query = apply_sort(
        base_query,
        User,
        params.sort_by,
        params.sort_order,
    )

    # 📄 pagination
    query = apply_pagination(
        query,
        params.page,
        params.page_size,
    )

    items = query.all()

    return ListResponse(
        items=items,
        page=params.page,
        page_size=params.page_size,
        total=total,
    )


def get_user(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)

# ===============================
# COMMAND
# ===============================

def create_user(
    db: Session,
    data: UserCreate,
) -> User:
    hashed_password = hash_password(data.password)

    user = User(
        username=data.username,
        full_name=data.full_name,
        password_hash=hashed_password,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(
    db: Session,
    user: User,
    data: UserUpdate,
) -> User:
    payload = data.model_dump(exclude_unset=True)

    if "password" in payload:
        payload["password_hash"] = hash_password(payload.pop("password"))

    for field, value in payload.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user: User):
    db.delete(user)
    db.commit()