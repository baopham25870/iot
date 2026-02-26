from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from core.database import get_db
from core.dependencies import require_telemetry_api_key
from schemas.telemetry import HeartbeatIn, HeartbeatOut
from modules.telemetry import service

router = APIRouter(
    prefix="/telemetry",
    tags=["Telemetry"],
)


@router.post(
    "/heartbeat",
    response_model=HeartbeatOut,
)
def heartbeat(
    data: HeartbeatIn,
    db: Session = Depends(get_db),
    _: None = Depends(require_telemetry_api_key),
):
    asset = service.process_heartbeat(db, data)
    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Asset not found",
        )

    return {
        "ok": True,
        "server_time": datetime.now(timezone.utc),
    }