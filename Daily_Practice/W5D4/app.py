
from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from database import SessionLocal
from models import Author, Book, Member

app = Flask(__name__)


# -------------------------------
# Helper functions
# -------------------------------

def author_data(author):
    return {
        "id": author.id,
        "name": author.name,
        "email": author.email
    }


def book_data(book):
    return {
        "id": book.id,
        "title": book.title,
        "author_id": book.author_id
    }


def member_data(member):
    return {
        "id": member.id,
        "name": member.name,
        "email": member.email
    }


def get_request_data():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


# -------------------------------
# HOME
# -------------------------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Library Management API is running"
    })


# =================================
# AUTHOR CRUD
# =================================

# CREATE AUTHOR
@app.route("/authors", methods=["POST"])
def add_author():

    data = get_request_data()

    if data is None or not data.get("name"):
        return jsonify({"error": "Author name is required"}), 400

    db = SessionLocal()

    try:
        author = Author(
            name=data["name"],
            email=data.get("email")
        )

        db.add(author)
        db.commit()
        db.refresh(author)

        return jsonify({
            "message": "Author added successfully",
            "author": author_data(author)
        }), 201

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Email already exists"}), 409

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# READ ALL AUTHORS
@app.route("/authors", methods=["GET"])
def get_authors():

    db = SessionLocal()

    try:
        authors = db.query(Author).all()

        return jsonify([
            author_data(author) for author in authors
        ]), 200

    finally:
        db.close()


# READ SINGLE AUTHOR
@app.route("/authors/<int:author_id>", methods=["GET"])
def get_author(author_id):

    db = SessionLocal()

    try:
        author = db.get(Author, author_id)

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        return jsonify(author_data(author)), 200

    finally:
        db.close()


# UPDATE AUTHOR
@app.route("/authors/<int:author_id>", methods=["PUT"])
def update_author(author_id):

    data = get_request_data()

    if data is None:
        return jsonify({"error": "Invalid JSON body"}), 400

    db = SessionLocal()

    try:
        author = db.get(Author, author_id)

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        if "name" in data:
            if not data["name"]:
                return jsonify({"error": "Name cannot be empty"}), 400
            author.name = data["name"]

        if "email" in data:
            author.email = data["email"]

        db.commit()

        return jsonify({
            "message": "Author updated successfully",
            "author": author_data(author)
        }), 200

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Email already exists"}), 409

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# DELETE AUTHOR
@app.route("/authors/<int:author_id>", methods=["DELETE"])
def delete_author(author_id):

    db = SessionLocal()

    try:
        author = db.get(Author, author_id)

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        db.delete(author)
        db.commit()

        return jsonify({
            "message": "Author deleted successfully"
        }), 200

    except IntegrityError:
        db.rollback()
        return jsonify({
            "error": "Cannot delete author because books are associated with this author"
        }), 409

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# =================================
# BOOK CRUD
# =================================

# CREATE BOOK
@app.route("/books", methods=["POST"])
def add_book():

    data = get_request_data()

    if data is None or not data.get("title") or data.get("author_id") is None:
        return jsonify({
            "error": "Title and author_id are required"
        }), 400

    db = SessionLocal()

    try:
        author = db.get(Author, data["author_id"])

        if author is None:
            return jsonify({"error": "Author not found"}), 404

        book = Book(
            title=data["title"],
            author_id=author.id
        )

        db.add(book)
        db.commit()
        db.refresh(book)

        return jsonify({
            "message": "Book added successfully",
            "book": book_data(book)
        }), 201

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# READ ALL BOOKS
@app.route("/books", methods=["GET"])
def get_books():

    db = SessionLocal()

    try:
        books = db.query(Book).all()

        return jsonify([
            book_data(book) for book in books
        ]), 200

    finally:
        db.close()


# READ SINGLE BOOK
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):

    db = SessionLocal()

    try:
        book = db.get(Book, book_id)

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        return jsonify(book_data(book)), 200

    finally:
        db.close()


# UPDATE BOOK
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):

    data = get_request_data()

    if data is None:
        return jsonify({"error": "Invalid JSON body"}), 400

    db = SessionLocal()

    try:
        book = db.get(Book, book_id)

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        if "title" in data:
            if not data["title"]:
                return jsonify({"error": "Title cannot be empty"}), 400
            book.title = data["title"]

        if "author_id" in data:
            author = db.get(Author, data["author_id"])

            if author is None:
                return jsonify({"error": "Author not found"}), 404

            book.author_id = author.id

        db.commit()

        return jsonify({
            "message": "Book updated successfully",
            "book": book_data(book)
        }), 200

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# DELETE BOOK
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    db = SessionLocal()

    try:
        book = db.get(Book, book_id)

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        db.delete(book)
        db.commit()

        return jsonify({
            "message": "Book deleted successfully"
        }), 200

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# =================================
# MEMBER CRUD
# =================================

# CREATE MEMBER
@app.route("/members", methods=["POST"])
def add_member():

    data = get_request_data()

    if data is None or not data.get("name"):
        return jsonify({"error": "Member name is required"}), 400

    db = SessionLocal()

    try:
        member = Member(
            name=data["name"],
            email=data.get("email")
        )

        db.add(member)
        db.commit()
        db.refresh(member)

        return jsonify({
            "message": "Member added successfully",
            "member": member_data(member)
        }), 201

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Email already exists"}), 409

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# READ ALL MEMBERS
@app.route("/members", methods=["GET"])
def get_members():

    db = SessionLocal()

    try:
        members = db.query(Member).all()

        return jsonify([
            member_data(member) for member in members
        ]), 200

    finally:
        db.close()


# READ SINGLE MEMBER
@app.route("/members/<int:member_id>", methods=["GET"])
def get_member(member_id):

    db = SessionLocal()

    try:
        member = db.get(Member, member_id)

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        return jsonify(member_data(member)), 200

    finally:
        db.close()


# UPDATE MEMBER
@app.route("/members/<int:member_id>", methods=["PUT"])
def update_member(member_id):

    data = get_request_data()

    if data is None:
        return jsonify({"error": "Invalid JSON body"}), 400

    db = SessionLocal()

    try:
        member = db.get(Member, member_id)

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        if "name" in data:
            if not data["name"]:
                return jsonify({"error": "Name cannot be empty"}), 400
            member.name = data["name"]

        if "email" in data:
            member.email = data["email"]

        db.commit()

        return jsonify({
            "message": "Member updated successfully",
            "member": member_data(member)
        }), 200

    except IntegrityError:
        db.rollback()
        return jsonify({"error": "Email already exists"}), 409

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# DELETE MEMBER
@app.route("/members/<int:member_id>", methods=["DELETE"])
def delete_member(member_id):

    db = SessionLocal()

    try:
        member = db.get(Member, member_id)

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        db.delete(member)
        db.commit()

        return jsonify({
            "message": "Member deleted successfully"
        }), 200

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()


# =================================
# RUN APPLICATION
# =================================

if __name__ == "__main__":
    app.run(debug=True)
