from datetime import datetime
from api.extension import db


class Trainee(db.Model):
    __tablename__ = "trainees"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    joined = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )