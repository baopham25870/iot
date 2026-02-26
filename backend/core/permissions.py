from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.dependencies import get_current_user
from core.enums import ProjectRole
from models.user import User
from models.project_member import ProjectMember
from models.asset import Asset


# ==================================================
# GLOBAL PERMISSION
# ==================================================

def require_global_admin(
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_global_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    return current_user


# ==================================================
# PROJECT-BASED PERMISSIONS
# ==================================================

def require_project_role(allowed_roles: list[ProjectRole]):
    def _dependency(
        project_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ):
        membership = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == current_user.id,
            )
            .first()
        )

        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not a member of this project",
            )

        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient project permission",
            )

        return membership

    return _dependency


require_project_admin = require_project_role(
    [ProjectRole.project_admin]
)

require_project_member = require_project_role(
    [ProjectRole.project_admin, ProjectRole.user]
)


# ==================================================
# ASSET-BASED PERMISSIONS
# ==================================================

def require_asset_project_role(allowed_roles: list[ProjectRole]):
    """
    Resolve project_id from asset_id
    and check user's role in that project
    """

    def _dependency(
        asset_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ):
        asset = db.get(Asset, asset_id)
        if not asset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Asset not found",
            )

        membership = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == asset.project_id,
                ProjectMember.user_id == current_user.id,
            )
            .first()
        )

        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not a member of this project",
            )

        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient project permission",
            )

        # return asset for downstream usage
        return asset

    return _dependency


require_asset_admin = require_asset_project_role(
    [ProjectRole.project_admin]
)

require_asset_member = require_asset_project_role(
    [ProjectRole.project_admin, ProjectRole.user]
)