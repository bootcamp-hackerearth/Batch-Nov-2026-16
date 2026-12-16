
from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app()

with app.app_context():

    # --------------------------------------------------
    # 1. CREATE: Add a new Author and commit
    # --------------------------------------------------

    print("\n--- CREATE AUTHOR ---")

    new_author = Author(
        name="Session Demo",
        country="India"
    )

    db.session.add(new_author)
    db.session.commit()

    print("Author created successfully!")
    print("Generated Author ID:", new_author.id)


    # --------------------------------------------------
    # 2. UPDATE: Modify an existing Author
    # --------------------------------------------------

    print("\n--- UPDATE AUTHOR ---")

    author = db.session.get(Author, new_author.id)

    if author:
        author.country = "USA"

        # No db.session.add() is needed here.
        # SQLAlchemy automatically tracks the change.

        db.session.commit()

        # Fetch again to confirm the updated value.
        db.session.expire_all()
        updated_author = db.session.get(Author, new_author.id)

        print("Author updated successfully!")
        print("Author name:", updated_author.name)
        print("Updated country:", updated_author.country)


    # --------------------------------------------------
    # 3. COMMIT: Create Author and Book in one transaction
    # --------------------------------------------------

    print("\n--- COMMIT AUTHOR AND BOOK ---")

    atomic_author = Author(
        name="Atomic Author",
        country="India"
    )

    atomic_book = Book(
        title="Transaction Basics",
        author=atomic_author
    )

    db.session.add(atomic_author)
    db.session.add(atomic_book)

    # Flush sends INSERT statements to the database
    # and generates IDs without committing the transaction.
    db.session.flush()

    print("Author ID:", atomic_author.id)
    print("Book ID:", atomic_book.id)

    # Both records are saved together.
    db.session.commit()

    print("Author and Book committed successfully!")


    # --------------------------------------------------
    # 4. ROLLBACK: Create Author and Book, then rollback
    # --------------------------------------------------

    print("\n--- ROLLBACK AUTHOR AND BOOK ---")

    rollback_author = Author(
        name="Rollback Author",
        country="India"
    )

    rollback_book = Book(
        title="Rollback Book",
        author=rollback_author
    )

    db.session.add(rollback_author)
    db.session.add(rollback_book)

    db.session.flush()

    # Store IDs before rollback for verification.
    rollback_author_id = rollback_author.id
    rollback_book_id = rollback_book.id

    print("Temporary Author ID:", rollback_author_id)
    print("Temporary Book ID:", rollback_book_id)

    # Undo both INSERT operations.
    db.session.rollback()

    # Check whether either record exists.
    author_check = db.session.get(Author, rollback_author_id)
    book_check = db.session.get(Book, rollback_book_id)

    print("Author exists after rollback:", author_check is not None)
    print("Book exists after rollback:", book_check is not None)

    print("\nSession exercises completed!")
