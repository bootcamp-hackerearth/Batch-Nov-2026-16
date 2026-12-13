
import uuid
from datetime import datetime, timezone

from extensions import db


class NCR(db.Model):
    __tablename__ = "ncr"

    ncr_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    source = db.Column(db.String(30), nullable=False)
    item_id = db.Column(db.String(100), nullable=False)

    lot_id = db.Column(db.String(36), nullable=True)
    serial_no = db.Column(db.String(100), nullable=True)

    quantity = db.Column(db.Numeric(12, 3), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)

    status = db.Column(db.String(30), nullable=False, default="open")
    repeat_flag = db.Column(db.Boolean, nullable=False, default=False)

    detected_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    detected_by = db.Column(db.String(100), nullable=False)
