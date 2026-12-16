
from api import create_app
from api.extensions import db
from api.models.author import Author

app = create_app()

if __name__ == "__main__":

    with app.app_context():

        # Test database connection
        with db.engine.connect() as connection:
            print("MySQL connection successful!")

        # Create authors table
        db.create_all()

        print("Author table created successfully!")

        print("Table name:", Author.__tablename__)
        print("Columns:", list(Author.__table__.columns.keys()))

    app.run(debug=True, use_reloader=False)
