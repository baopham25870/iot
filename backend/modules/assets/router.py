from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.permissions import (
    require_project_admin,
    require_project_member,
    require_asset_admin,
    require_asset_member,
)
from modules.assets import service
from schemas.asset import (
    AssetCreate,
    AssetUpdate,
    AssetResponse,
    AssetRelationCreate,
    AssetRelationResponse,
    AssetListQueryParams,
)
from schemas.asset_tree import AssetTreeBox
from schemas.asset_network import (
    AssetNetworkCreate,
    AssetNetworkUpdate,
    AssetNetworkResponse,
)
from schemas.common import ListResponse

router = APIRouter(tags=["Assets"])


# ===============================
# LIST ASSETS (READ)
# ===============================

@router.get(
    "/projects/{project_id}/assets",
    response_model=ListResponse[AssetResponse],
)
def list_assets(
    project_id: int,
    params: AssetListQueryParams = Depends(),
    membership=Depends(require_project_member),
    db=Depends(get_db),
):
    print("PARAMS TYPE:", type(params))
    print("PARAMS DUMP:", params.model_dump())
    return service.list_assets(db, project_id, params)

# ===============================
# CREATE ASSET (PROJECT ADMIN)
# ===============================

@router.post(
    "/projects/{project_id}/assets",
    response_model=AssetResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_asset(
    project_id: int,
    data: AssetCreate,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    return service.create_asset(db, project_id, data)


# ===============================
# UPDATE ASSET (PROJECT ADMIN)
# ===============================

@router.put(
    "/assets/{asset_id}",
    response_model=AssetResponse,
)
def update_asset(
    asset_id: int,
    data: AssetUpdate,
    asset=Depends(require_asset_admin),
    db: Session = Depends(get_db),
):
    return service.update_asset(db, asset, data)


# ===============================
# DELETE ASSET (PROJECT ADMIN)
# ===============================

@router.delete(
    "/assets/{asset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_asset(
    asset_id: int,
    asset=Depends(require_asset_admin),
    db: Session = Depends(get_db),
):
    service.delete_asset(db, asset)


# ===============================
# CREATE ASSET RELATION (PROJECT ADMIN)
# ===============================

@router.post(
    "/projects/{project_id}/asset-relations",
    response_model=AssetRelationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_relation(
    project_id: int,
    data: AssetRelationCreate,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    return service.create_asset_relation(db, data)


# ===============================
# ASSET TREE (BOX -> CAMERA)
# ===============================

@router.get(
    "/projects/{project_id}/assets/tree",
    response_model=list[AssetTreeBox],
)
def get_asset_tree(
    project_id: int,
    membership=Depends(require_project_member),
    db: Session = Depends(get_db),
):
    return service.get_asset_tree(db, project_id)


# ===============================
# GET ASSET NETWORK (READ)
# ===============================

@router.get(
    "/assets/{asset_id}/network",
    response_model=AssetNetworkResponse,
)
def get_asset_network(
    asset_id: int,
    asset=Depends(require_asset_member),
    db: Session = Depends(get_db),
):
    config = service.get_asset_network(db, asset_id)
    if not config:
        raise HTTPException(status_code=404, detail="Network config not found")
    return config


# ===============================
# CREATE ASSET NETWORK (ADMIN)
# ===============================

@router.post(
    "/assets/{asset_id}/network",
    response_model=AssetNetworkResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_asset_network(
    asset_id: int,
    data: AssetNetworkCreate,
    asset=Depends(require_asset_admin),
    db: Session = Depends(get_db),
):
    existing = service.get_asset_network(db, asset_id)
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Network config already exists",
        )

    return service.create_asset_network(db, asset_id, data)


# ===============================
# UPDATE ASSET NETWORK (ADMIN)
# ===============================

@router.put(
    "/assets/{asset_id}/network",
    response_model=AssetNetworkResponse,
)
def update_asset_network(
    asset_id: int,
    data: AssetNetworkUpdate,
    asset=Depends(require_asset_admin),
    db: Session = Depends(get_db),
):
    config = service.get_asset_network(db, asset_id)
    if not config:
        raise HTTPException(status_code=404, detail="Network config not found")

    return service.update_asset_network(db, config, data)


# ===============================
# DELETE ASSET NETWORK (ADMIN)
# ===============================

@router.delete(
    "/assets/{asset_id}/network",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_asset_network(
    asset_id: int,
    asset=Depends(require_asset_admin),
    db: Session = Depends(get_db),
):
    config = service.get_asset_network(db, asset_id)
    if not config:
        raise HTTPException(status_code=404, detail="Network config not found")

    service.delete_asset_network(db, config)