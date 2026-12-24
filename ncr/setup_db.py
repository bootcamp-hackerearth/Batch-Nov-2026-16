from argparse import ArgumentParser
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

MANUFACTURING_ITEMS = [
    ("ITM-1001", "Flange casting FC-120", "Castings"),
    ("ITM-1002", "Flange casting FC-200", "Castings"),
    ("ITM-1003", "Housing casting HC-35", "Castings"),
    ("ITM-1004", "Gear blank GB-60", "Gears"),
    ("ITM-1005", "Gear shaft GS-22", "Shafts"),
    ("ITM-1006", "Drive shaft DS-40", "Shafts"),
    ("ITM-1007", "Hex bolt M10x40", "Fasteners"),
    ("ITM-1008", "Hex bolt M12x60", "Fasteners"),
    ("ITM-1009", "Spacer sleeve SS-8", "Fasteners"),
    ("ITM-1010", "Bearing cap BC-90", "Castings"),
    ("ITM-1011", "Seal ring SR-50", "Seals"),
    ("ITM-1012", "Oil seal OS-75", "Seals"),
    ("ITM-1013", "Bearing race BR-30", "Bearings"),
    ("ITM-1014", "Bearing cage BG-30", "Bearings"),
    ("ITM-1015", "Cover plate CP-15", "Sheet metal"),
]

def seed_users(cursor):
    for user_id, name, role in DEMO_USERS:
        cursor.execute("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users (user_id, name, email, `role`) VALUES (%s, %s, %s, %s)
            """, (user_id, name, user_id.lower() + "@example.com", role))

def seed_items(cursor):
    for item_id, description, family in MANUFACTURING_ITEMS:
        cursor.execute("SELECT item_id FROM item_master WHERE item_id = %s", (item_id,))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO item_master (item_id, description, item_family) VALUES (%s, %s, %s)
            """, (item_id, description, family))

def setup_database(db_name):
    # Flask-Migrate creates the tables and audit triggers before seeding.
    with connect_db(db_name) as connection, connection.cursor() as cursor:
        seed_users(cursor)
        seed_items(cursor)
        connection.commit()

if __name__ == "__main__":
    parser = ArgumentParser(description="Seed demo users and manufacturing items after migration.")
    parser.add_argument("--test", action="store_true", help="Seed the separate test database.")
    args = parser.parse_args()
    if args.test:
        if not DB_NAME or not TEST_DB_NAME:
            parser.error("Set DB_NAME and TEST_DB_NAME in ncr/.env.")
        if not TEST_DB_NAME.endswith("_test") or TEST_DB_NAME.casefold() == DB_NAME.casefold():
            parser.error("TEST_DB_NAME must be a separate database ending in _test.")
    db_name = TEST_DB_NAME if args.test else DB_NAME
    setup_database(db_name)
    print(f"Demo users and manufacturing items are ready in {db_name}.")
