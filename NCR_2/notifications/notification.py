
import uuid
from datetime import datetime, timezone

from extensions import db


class Notification(db.Model):
    __tablename__ = "notification"

    notification_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    ncr_id = db.Column(
        db.String(36),
        db.ForeignKey("ncr.ncr_id"),
        nullable=False
    )

    recipient = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    is_read = db.Column(db.Boolean, nullable=False, default=False)
