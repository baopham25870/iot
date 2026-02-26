from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.asset import Asset
from models.asset_link import AssetLink
from models.asset_network import AssetNetworkConfig
from core.query_builder import (
    apply_search,
    apply_sort,
    apply_pagination,
    apply_equals,
)
from schemas.asset import AssetListQueryParams
from schemas.common import ListResponse
# ===============================
# QUERY
# ===============================

def list_assets(
    db,
    project_id: int,
    params: AssetListQueryParams,
    ):

    base_query = (
        db.query(Asset)
        .filter(Asset.project_id == project_id)
    )

    # 🔍 search
    base_query = apply_search(
        base_query,
        params.keyword,
        fields=[Asset.asset_code, Asset.asset_name],
    )

    # 🎯 filters
    base_query = apply_equals(base_query, Asset, "status", params.status)
    base_query = apply_equals(base_query, Asset, "asset_category", params.asset_category)
    base_query = apply_equals(base_query, Asset, "asset_model", params.asset_model)
    base_query = apply_equals(base_query, Asset, "location_id", params.location_id)

    # 🔢 total count (TRƯỚC pagination)
    total = base_query.count()

    # ↕ sort
    query = apply_sort(
        base_query,
        Asset,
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


def get_asset(db: Session, asset_id: int) -> Asset | None:
    return db.get(Asset, asset_id)


# ===============================
# COMMAND
# ===============================

def create_asset(db: Session, project_id: int, data):
    asset = Asset(
        project_id=project_id,
        **data.model_dump(),
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


def update_asset(db: Session, asset: Asset, data):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(asset, field, value)

    db.commit()
    db.refresh(asset)
    return asset


def delete_asset(db: Session, asset: Asset):
    db.delete(asset)
    db.commit()


# ===============================
# RELATION
# ===============================

def create_asset_relation(db: Session, data):
    exists = (
        db.query(AssetLink)
        .filter(
            AssetLink.parent_asset_id == data.parent_asset_id,
            AssetLink.child_asset_id == data.child_asset_id,
        )
        .first()
    )

    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Asset relation already exists",
        )

    link = AssetLink(
        parent_asset_id=data.parent_asset_id,
        child_asset_id=data.child_asset_id,
        relation_type=data.relation_type,
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return link

def get_asset_tree(db: Session, project_id: int):
    """
    Build tree:
    Box -> Camera (relation_type = manage)
    """

    # 1️⃣ lấy tất cả asset trong project
    assets = (
        db.query(Asset)
        .filter(Asset.project_id == project_id)
        .all()
    )

    asset_map = {a.id: a for a in assets}

    # 2️⃣ tách box
    boxes = [
        a for a in assets
        if a.asset_category == AssetCategory.box
    ]

    # 3️⃣ lấy relation manage
    relations = (
        db.query(AssetLink)
        .filter(
            AssetLink.relation_type == AssetRelation.manage,
            AssetLink.parent_asset_id.in_(asset_map.keys()),
        )
        .all()
    )

    # 4️⃣ build map box_id -> [camera]
    children_map: dict[int, list[Asset]] = {}

    for r in relations:
        parent = asset_map.get(r.parent_asset_id)
        child = asset_map.get(r.child_asset_id)

        if not parent or not child:
            continue

        if parent.asset_category != AssetCategory.box:
            continue

        if child.asset_category != AssetCategory.camera:
            continue

        children_map.setdefault(parent.id, []).append(child)

    # 5️⃣ build tree result
    result = []
    for box in boxes:
        result.append(
            {
                "id": box.id,
                "asset_code": box.asset_code,
                "asset_name": box.asset_name,
                "asset_model": box.asset_model,
                "status": box.status,
                "location_id": box.location_id,
                "last_seen": box.last_seen,
                "cameras": children_map.get(box.id, []),
            }
        )

    return result

def get_asset_network(db: Session, asset_id: int):
    return (
        db.query(AssetNetworkConfig)
        .filter(AssetNetworkConfig.asset_id == asset_id)
        .first()
    )


def create_asset_network(db: Session, asset_id: int, data):
    payload = _normalize_network_payload(data.model_dump())

    config = AssetNetworkConfig(
        asset_id=asset_id,
        **payload,
    )
    
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


def update_asset_network(db: Session, config: AssetNetworkConfig, data):
    payload = _normalize_network_payload(
    data.model_dump(exclude_unset=True)
    )

    for field, value in payload.items():
        setattr(config, field, value)

    db.commit()
    db.refresh(config)
    return config


def delete_asset_network(db: Session, config: AssetNetworkConfig):
    db.delete(config)
    db.commit()

def _normalize_network_payload(data: dict) -> dict:
    """
    Convert IPvAnyAddress / list[IPvAnyAddress] -> str
    """
    result = {}

    for k, v in data.items():
        if v is None:
            result[k] = None
        elif isinstance(v, list):
            result[k] = [str(x) for x in v]
        else:
            result[k] = str(v)

    return result