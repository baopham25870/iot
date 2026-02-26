from sqlalchemy.orm import Session
from sqlalchemy import func

from models.location import Location
from schemas.location import (
    LocationCreate,
    LocationUpdate,
    LocationListQueryParams,
)
from schemas.common import ListResponse
from core.query_builder import (
    apply_search,
    apply_sort,
    apply_pagination,
)


# ===============================
# QUERY
# ===============================

def list_locations(
    db: Session,
    project_id: int,
    params: LocationListQueryParams,
):
    base_query = (
        db.query(Location)
        .filter(Location.project_id == project_id)
    )

    # 🔍 search
    base_query = apply_search(
        base_query,
        params.keyword,
        fields=[
            Location.code,
            Location.name,
            Location.address,
        ],
    )

    # 🔢 total count (BEFORE pagination)
    total = base_query.with_entities(func.count()).scalar()

    # ↕ sort
    query = apply_sort(
        base_query,
        Location,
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


def get_location(db: Session, location_id: int) -> Location | None:
    return db.get(Location, location_id)


# ===============================
# COMMAND
# ===============================

def create_location(
    db: Session,
    project_id: int,
    data: LocationCreate,
):
    location = Location(
        project_id=project_id,
        **data.model_dump(),
    )
    db.add(location)
    db.commit()
    db.refresh(location)
    return location


def update_location(
    db: Session,
    location: Location,
    data: LocationUpdate,
):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(location, field, value)

    db.commit()
    db.refresh(location)
    return location


def delete_location(db: Session, location: Location):
    db.delete(location)
    db.commit()