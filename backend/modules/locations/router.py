from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.permissions import (
    require_project_admin,
    require_project_member,
)
from modules.locations import service
from schemas.location import (
    LocationCreate,
    LocationUpdate,
    LocationResponse,
    LocationListQueryParams,
)
from schemas.common import ListResponse


router = APIRouter(tags=["Locations"])


# ===============================
# LIST LOCATIONS
# ===============================

@router.get(
    "/projects/{project_id}/locations",
    response_model=ListResponse[LocationResponse],
)
def list_locations(
    project_id: int,
    params: LocationListQueryParams = Depends(),
    membership=Depends(require_project_member),
    db: Session = Depends(get_db),
):
    return service.list_locations(db, project_id, params)


# ===============================
# CREATE LOCATION
# ===============================

@router.post(
    "/projects/{project_id}/locations",
    response_model=LocationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_location(
    project_id: int,
    data: LocationCreate,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    return service.create_location(db, project_id, data)


# ===============================
# UPDATE LOCATION
# ===============================
@router.put(
    "/projects/{project_id}/locations/{location_id}",
    response_model=LocationResponse,
)
def update_location(
    project_id: int,
    location_id: int,
    data: LocationUpdate,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    location = service.get_location(db, location_id)
    if not location or location.project_id != project_id:
        raise HTTPException(404, "Location not found")

    return service.update_location(db, location, data)


# ===============================
# DELETE LOCATION
# ===============================
@router.delete(
    "/projects/{project_id}/locations/{location_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_location(
    project_id: int,
    location_id: int,
    membership=Depends(require_project_admin),
    db: Session = Depends(get_db),
):
    location = service.get_location(db, location_id)
    if not location or location.project_id != project_id:
        raise HTTPException(404, "Location not found")

    service.delete_location(db, location)