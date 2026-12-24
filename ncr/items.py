from ncr.config import connect_db
from ncr.exceptions import IntakeValidationError

def list_items(db_name):
    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT item_id, description, item_family FROM item_master ORDER BY item_id")
        return cursor.fetchall()

def require_item(cursor, item_id):
    # Keep the item available until the NCR transaction finishes.
    cursor.execute("SELECT item_id FROM item_master WHERE item_id = %s FOR SHARE", (item_id.strip(),))
    item = cursor.fetchone()
    if item is None:
        raise IntakeValidationError("Unknown item_id.")

    # Repeat detection groups NCRs by the exact ID stored in the catalogue.
    return item["item_id"]