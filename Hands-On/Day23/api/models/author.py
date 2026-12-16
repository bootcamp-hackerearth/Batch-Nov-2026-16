
from api.extensions import db


# Original Day 19 SQL:
#
# CREATE TABLE authors (
#     id INT AUTO_INCREMENT PRIMARY KEY,
#     name VARCHAR(100) NOT NULL,
#     country VARCHAR(50)
# );


class Author(db.Model):

    __tablename__ = "authors"

    # INT AUTO_INCREMENT PRIMARY KEY
    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    # VARCHAR(100) NOT NULL
    name = db.Column(
        db.String(100),
        nullable=False
    )

    # VARCHAR(50)
    country = db.Column(
        db.String(50),
        nullable=True
    )

    # Relationship with Book model
    books = db.relationship(
        "Book",
        back_populates="author"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country
        }
