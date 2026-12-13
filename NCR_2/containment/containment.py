
from extensions import db


class Containment(db.Model):
    __tablename__ = "containment"

    ncr_id = db.Column(
        db.String(36),
        db.ForeignKey("ncr.ncr_id"),
        primary_key=True
    )

    action = db.Column(db.Text, nullable=False)
    owner = db.Column(db.String(100), nullable=False)

    done_at = db.Column(db.DateTime, nullable=True)

    lot_hold = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )
