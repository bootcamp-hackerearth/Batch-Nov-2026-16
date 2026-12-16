
from api import create_app
from api.extensions import db
from api.models import Author, Book

from sqlalchemy.orm import joinedload

app = create_app()

with app.app_context():

    # Create tables if they do not exist
    db.create_all()

    # Add sample data if the authors table is empty
    if Author.query.count() == 0:
        author1 = Author(name="Ravi", country="India")
        author2 = Author(name="John", country="USA")
        author3 = Author(name="Amit", country="India")

        db.session.add_all([author1, author2, author3])
        db.session.flush()

        db.session.add_all([
            Book(title="Python Basics", author=author1),
            Book(title="Flask Guide", author=author1),
            Book(title="SQL Fundamentals", author=author2)
        ])

        db.session.commit()

    # ---------------------------------
# PART 1: N+1 PROBLEM
# ---------------------------------

authors = Author.query.all()

for author in authors:
    print(author.name, len(author.books))

# SQL SELECT statement count: 4


# ---------------------------------
# PART 2: FIX USING JOINEDLOAD
# ---------------------------------

authors = (
    Author.query
    .options(joinedload(Author.books))
    .all()
)

for author in authors:
    print(author.name, len(author.books))

# SQL SELECT statement count: 1
