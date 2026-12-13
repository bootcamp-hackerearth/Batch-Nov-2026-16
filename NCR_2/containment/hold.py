
import uuid
from datetime import datetime, timezone

from extensions import db


class LotHold(db.Model):
    __tablename__ = "lot_hold"

    hold_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    ncr_id = db.Column(
        db.String(36),
        db.ForeignKey("ncr.ncr_id"),
        nullable=False
    )

    lot_id = db.Column(db.String(36), nullable=True)
    item_id = db.Column(db.String(100), nullable=False)
    reason = db.Column(db.Text, nullable=False)

    active = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
