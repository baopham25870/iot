from enum import Enum


# ==================================================
# ASSET
# ==================================================

class AssetCategory(str, Enum):
    """
    DB enum: asset_category_enum
    """
    box = "box"
    camera = "camera"


class AssetModel(str, Enum):
    """
    DB enum: asset_model_enum
    """
    lpr = "lpr"
    tf = "tf"
    ptz = "ptz"


class AssetStatus(str, Enum):
    """
    DB enum: asset_status_enum
    """
    active = "active"
    inactive = "inactive"
    broken = "broken"
    under_warranty = "under_warranty"


class AssetRelation(str, Enum):
    """
    DB enum: asset_relation_enum

    manage  = box quản lý camera (nghiệp vụ)
    connect = kết nối kỹ thuật / topology
    """
    manage = "manage"
    connect = "connect"


# ==================================================
# PROJECT / PERMISSION
# ==================================================

class ProjectRole(str, Enum):
    """
    DB enum: project_role_enum
    """
    global_admin = "global_admin"
    project_admin = "project_admin"
    user = "user"


# ==================================================
# WARRANTY
# ==================================================

class WarrantyStatus(str, Enum):
    """
    DB enum: warranty_status_enum
    """
    open = "open"
    in_progress = "in_progress"
    closed = "closed"
    rejected = "rejected"