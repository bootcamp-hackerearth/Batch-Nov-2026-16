from decimal import Decimal, InvalidOperation
from uuid import UUID, uuid4
from ncr.config import connect_db
from ncr.containment.hold import hold_critical_lot
from ncr.items import require_item
from ncr.users import require_user

def optional_text(data, field):
    value = data.get(field)

    if value is None:
        return None
    
    return value.strip() or None

def validate_ncr(data):
    if not isinstance(data, dict):
        return "Expected a JSON object."

    required_fields = ("source", "item_id", "severity", "description", "detected_by")

    for field in required_fields:
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            return f"{field} must be a non-empty string."

    if len(data["item_id"].strip()) > 20:
        return "item_id must be at most 20 characters."

    if data["source"] not in ("incoming", "in_process", "final", "customer", "audit"):
        return "Invalid NCR source."
    
    if data["severity"] not in ("minor", "major", "critical"):
        return "Invalid NCR severity."

    for field in ("lot_id", "serial_no"):
        value = data.get(field)

        if value is not None and not isinstance(value, str):
            return f"{field} must be a string."

    # Example lot UUID: d9631cd2-6abe-58c5-89cf-9e7d1583d377
    lot_id = optional_text(data, "lot_id")
    # Sample serials use SN-{ITEM_NUMBER}-{YYMMDD}-{SEQUENCE}, e.g. SN-1006-250727-0003.
    serial_no = optional_text(data, "serial_no")

    if data["source"] == "final" and not lot_id and not serial_no:
        return "Final source requires a lot_id or serial_no."
    
    if data["severity"] == "critical" and not lot_id and not serial_no:
        return "Critical NCRs require a lot ID or serial number."

    if lot_id:
        try:
            UUID(lot_id)
        except ValueError:
            return "lot_id must be a UUID."

    return validate_quantity(data.get("quantity"))

def validate_quantity(value):
    try:
        quantity = Decimal(str(value))
    except InvalidOperation:
        return "quantity must be numeric."
    # DECIMAL(12,3) allows nine digits before the decimal point.
    if not quantity.is_finite() or quantity >= 1_000_000_000:
        return "quantity is outside the allowed range for DECIMAL(12,3)."
    
    if quantity <= 0:
        return "quantity must be greater than zero."

    if quantity != round(quantity, 3):
        return "quantity must have at most three decimal places."
    
    return None

def create_ncr(data, db_name):
    ncr_id = uuid4()
    lot_id = optional_text(data, "lot_id")

    if lot_id:
        lot_id = UUID(lot_id).hex

    sql = """
        INSERT INTO ncr (
            ncr_id, source, item_id, lot_id, serial_no, quantity, severity,
            description, detected_by, status, repeat_flag, detected_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'open', FALSE, UTC_TIMESTAMP(6))
    """

    with connect_db(db_name) as connection, connection.cursor(dictionary=True) as cursor:
        detector = require_user(cursor, data["detected_by"])
        item_id = require_item(cursor, data["item_id"])
        cursor.execute(sql, (
            ncr_id.hex, data["source"], item_id, lot_id, optional_text(data, "serial_no"),
            round(Decimal(str(data["quantity"])), 3), data["severity"], data["description"].strip(), detector,
        ))

        if data["severity"] == "critical":
            hold_critical_lot(cursor, ncr_id.hex, lot_id)

        connection.commit()
        
    return ncr_id