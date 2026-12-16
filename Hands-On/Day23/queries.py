
from sqlalchemy import select, func

from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app()

with app.app_context():

    # ==================================================
    # 1. WHERE ONLY
    # Original SQL:
    # SELECT * FROM authors WHERE country = 'India';
    # ==================================================

    print("\n--- 1. AUTHORS FROM INDIA ---")

    stmt = select(Author).where(Author.country == "India")

    authors = db.session.execute(stmt).scalars().all()

    for author in authors:
        print(author.id, author.name, author.country)


    # ==================================================
    # 2. ORDER BY + LIMIT + OFFSET
    # Original SQL:
    # SELECT * FROM books
    # ORDER BY title ASC
    # LIMIT 2 OFFSET 1;
    # ==================================================

    print("\n--- 2. BOOKS WITH ORDER BY, LIMIT AND OFFSET ---")

    stmt = (
        select(Book)
        .order_by(Book.title.asc())
        .limit(2)
        .offset(1)
    )

    books = db.session.execute(stmt).scalars().all()

    for book in books:
        print(book.id, book.title, book.author_id)


    # ==================================================
    # 3. INNER JOIN
    # Original SQL:
    # SELECT authors.name, books.title
    # FROM authors
    # INNER JOIN books
    # ON authors.id = books.author_id;
    # ==================================================

    print("\n--- 3. INNER JOIN AUTHORS AND BOOKS ---")

    stmt = (
        select(Author.name, Book.title)
        .join(Book, Author.id == Book.author_id)
    )

    results = db.session.execute(stmt)

    for author_name, book_title in results:
        print("Author:", author_name, "| Book:", book_title)


    # ==================================================
    # 4. LEFT JOIN + GROUP BY + COUNT
    # Original SQL:
    # SELECT
    #     authors.id,
    #     authors.name,
    #     COUNT(books.id) AS book_count
    # FROM authors
    # LEFT JOIN books
    # ON authors.id = books.author_id
    # GROUP BY authors.id, authors.name;
    # ==================================================

    print("\n--- 4. AUTHOR BOOK COUNT ---")

    stmt = (
        select(
            Author.id,
            Author.name,
            func.count(Book.id).label("book_count")
        )
        .outerjoin(Book, Author.id == Book.author_id)
        .group_by(Author.id, Author.name)
    )

    results = db.session.execute(stmt)

    for author_id, author_name, book_count in results:
        print(
            "Author ID:", author_id,
            "| Name:", author_name,
            "| Book Count:", book_count
        )


    # ==================================================
    # 5. GROUP BY + HAVING + ORDER BY
    # Original SQL:
    # SELECT
    #     authors.id,
    #     authors.name,
    #     COUNT(books.id) AS book_count
    # FROM authors
    # INNER JOIN books
    # ON authors.id = books.author_id
    # GROUP BY authors.id, authors.name
    # HAVING COUNT(books.id) > 1
    # ORDER BY book_count DESC;
    # ==================================================

    print("\n--- 5. AUTHORS WITH MORE THAN ONE BOOK ---")

    stmt = (
        select(
            Author.id,
            Author.name,
            func.count(Book.id).label("book_count")
        )
        .join(Book, Author.id == Book.author_id)
        .group_by(Author.id, Author.name)
        .having(func.count(Book.id) > 1)
        .order_by(func.count(Book.id).desc())
    )

    results = db.session.execute(stmt)

    for author_id, author_name, book_count in results:
        print(
            "Author ID:", author_id,
            "| Name:", author_name,
            "| Book Count:", book_count
        )


    # ==================================================
    # 6. db.session.get() WITH NON-EXISTENT ID
    # ==================================================

    print("\n--- 6. CHECK NON-EXISTENT AUTHOR ---")

    author = db.session.get(Author, -1)

    print("Author found:", author)

    if author is None:
        print("No author found. db.session.get() returned None.")

    print("\nAll queries completed!")
