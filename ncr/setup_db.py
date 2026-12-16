from sqlalchemy import create_engine
from ncr.audit.log import protect_log
from ncr.config import DB_NAME, connect_db
from ncr.models import Base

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
    # SQLAlchemy creates missing tables. It leaves existing tables and data alone.
    engine = create_engine("mysql+mysqlconnector://", creator=lambda: connect_db(db_name))
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()

    with connect_db(db_name) as connection, connection.cursor() as cursor:
        protect_log(cursor)
        seed_users(cursor)
        connection.commit()

if __name__ == "__main__":
    setup_database(DB_NAME)
    print("Tables, audit triggers and demo users are ready.")