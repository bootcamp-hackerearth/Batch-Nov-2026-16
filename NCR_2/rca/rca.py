
from extensions import db


class RCA(db.Model):
    __tablename__ = "rca"

    ncr_id = db.Column(
        db.String(36),
        db.ForeignKey("ncr.ncr_id"),
        primary_key=True
    )

    method = db.Column(db.String(20), nullable=False)

    problem_statement = db.Column(db.Text, nullable=False)

    cause_chain = db.Column(db.JSON, nullable=False)

    root_cause_category = db.Column(
        db.String(30),
        nullable=False
    )

    approved_by = db.Column(db.String(100), nullable=True)

    approved_at = db.Column(db.DateTime, nullable=True)
