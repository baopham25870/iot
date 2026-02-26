from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.permissions import require_global_admin
from modules.users import service
from schemas.user_admin import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListQueryParams,
)
from schemas.common import ListResponse


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


# ===============================
# LIST USERS (GLOBAL ADMIN)
# ===============================

@router.get(
    "",
    response_model=ListResponse[UserResponse],
)
def list_users(
    params: UserListQueryParams = Depends(),
    current_user=Depends(require_global_admin),
    db: Session = Depends(get_db),
):
    return service.list_users(db, params)


# ===============================
# CREATE USER (GLOBAL ADMIN)
# ===============================

@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    data: UserCreate,
    current_user=Depends(require_global_admin),
    db: Session = Depends(get_db),
):
    return service.create_user(db, data)


# ===============================
# UPDATE USER (GLOBAL ADMIN)
# ===============================

@router.put(
    "/{user_id}",
    response_model=UserResponse,
)
def update_user(
    user_id: int,
    data: UserUpdate,
    current_user=Depends(require_global_admin),
    db: Session = Depends(get_db),
):
    user = service.get_user(db, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    return service.update_user(db, user, data)


# ===============================
# DELETE USER (GLOBAL ADMIN)
# ===============================

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user(
    user_id: int,
    current_user=Depends(require_global_admin),
    db: Session = Depends(get_db),
):
    user = service.get_user(db, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    service.delete_user(db, user)