from argparse import ArgumentParser
from pathlib import Path

from flask_migrate import upgrade
from ncr.app import create_app, create_test_app
from ncr.config import DB_NAME, TEST_DB_NAME, connect_db

DEMO_USERS = [
    ("INS001", "Inspector", "inspector"),
    ("QE001", "Quality Engineer 1", "quality_engineer"),
    ("QE002", "Quality Engineer 2", "quality_engineer"),
    ("QM001", "Quality Manager", "quality_manager"),
    ("DO001", "Department Owner 1", "department_owner"),
    ("DO002", "Department Owner 2", "department_owner"),
    ("AUD001", "Auditor", "auditor"),
]

def seed_users(cursor):
    for user_id, name, role in DEMO_USERS:
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users (user_id, name, email, `role`) VALUES (%s, %s, %s, %s)
            """, (user_id, name, user_id.lower() + "@example.com", role))

def setup_database(db_name):
    app = create_test_app() if db_name == TEST_DB_NAME else create_app(db_name)
    with app.app_context():
        upgrade(directory=str(Path(__file__).resolve().parents[1] / "migrations"))

    with connect_db(db_name) as connection, connection.cursor() as cursor:
        seed_users(cursor)
        connection.commit()


if __name__ == "__main__":
    parser = ArgumentParser(description="Apply migrations and seed the demo users.")
    parser.add_argument("--test", action="store_true", help="Use the separate test database.")
    args = parser.parse_args()
    name = TEST_DB_NAME if args.test else DB_NAME
    if not name:
        parser.error("Set DB_NAME and TEST_DB_NAME in ncr/.env.")
    setup_database(name)
    print(f"Schema and demo users ready in {name}.")
