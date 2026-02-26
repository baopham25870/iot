from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from models.asset import Asset


MAX_TIME_DRIFT_SECONDS = 300  # 5 minutes


def process_heartbeat(db: Session, data):
    """
    Handle incoming heartbeat
    """

    asset = (
        db.query(Asset)
        .filter(Asset.asset_code == data.asset_code)
        .first()
    )

    if not asset:
        return None

    now = datetime.now(timezone.utc)

    # Guard: tránh client gửi time lệch quá xa
    if abs((now - data.timestamp).total_seconds()) > MAX_TIME_DRIFT_SECONDS:
        last_seen = now
    else:
        last_seen = data.timestamp

    asset.last_seen = last_seen
    asset.status = data.status

    if data.img_link:
        asset.image_link = data.img_link

    asset.updated_at = now

    db.commit()
    return asset