
from extensions import db


class TransitionLog(db.Model):
    __tablename__ = "transition_log"

    id = db.Column(
        db.BigInteger,
        primary_key=True,
        autoincrement=True
    )

    entity = db.Column(db.String(20), nullable=False)

    entity_id = db.Column(db.String(36), nullable=False)

    from_status = db.Column(db.String(30), nullable=False)

    to_status = db.Column(db.String(30), nullable=False)

    actor = db.Column(db.String(100), nullable=False)

    at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.now()
    )
