
from api.extensions import db


class Book(db.Model):

    __tablename__ = "books"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    # Foreign key connects books.author_id to authors.id
    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.id"),
        nullable=False
    )

    # Connect Book model back to Author model
    author = db.relationship(
        "Author",
        back_populates="books"
    )
