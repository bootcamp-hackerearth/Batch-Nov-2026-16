
import uuid

from extensions import db


class CAPA(db.Model):
    __tablename__ = "capa"

    capa_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    ncr_id = db.Column(
        db.String(36),
        db.ForeignKey("ncr.ncr_id"),
        nullable=False
    )

    type = db.Column(db.String(20), nullable=False)
    action = db.Column(db.Text, nullable=False)
    owner = db.Column(db.String(100), nullable=False)

    due_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        default="open"
    )

    implemented_at = db.Column(db.DateTime, nullable=True)

    effectiveness_check_due = db.Column(
        db.Date,
        nullable=False
    )

    effectiveness_result = db.Column(
        db.String(20),
        nullable=True
    )

    evidence_ref = db.Column(db.Text, nullable=True)
