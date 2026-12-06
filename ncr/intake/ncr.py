from data.storage import load_records, save_records
from datetime import datetime
ALLOWED_SOURCES = [
    "incoming",
    "in_process",
    "final",
    "customer",
    "audit"
]

ALLOWED_SEVERITIES = [
    "minor",
    "major",
    "critical"
]


def validate_ncr(data):

    # Check required fields
    required_fields = [
        "source",
        "item_id",
        "quantity",
        "description",
        "severity",
        "detected_by",
        "detected_at"
    ]

    for field in required_fields:
        if not data.get(field):
            raise ValueError(f"{field} is required")

    # Check source
    if data["source"] not in ALLOWED_SOURCES:
        raise ValueError("Invalid NCR source")

    # Check severity
    if data["severity"] not in ALLOWED_SEVERITIES:
        raise ValueError("Invalid NCR severity")

    # Check lot_id or serial_no
    if not data.get("lot_id") and not data.get("serial_no"):
        raise ValueError("Either lot_id or serial_no is required")

    # Check quantity
    if not isinstance(data["quantity"], int) or data["quantity"] <= 0:
        raise ValueError("Quantity must be a positive integer")

    return True







def notify_quality_manager(ncr):

    if ncr["severity"] == "critical":

        # Automatically place the lot on hold
        ncr["lot_hold"] = True

        # Store notification details
        ncr["notification"] = {
            "recipient": "Quality Manager",
            "message": "A critical NCR has been reported.",
            "sent_at": datetime.now().isoformat()
        }

        print("\n!!! URGENT NOTIFICATION !!!")
        print("A critical NCR has been reported.")
        print(f"Item ID: {ncr['item_id']}")
        print("Lot placed on hold automatically.")
        print("Notification sent to Quality Manager.")

def create_ncr(data):

    # First validate the NCR
    validate_ncr(data)

    # Load existing NCR records
    ncr_records = load_records()

    # Generate NCR ID
    data["ncr_id"] = f"NCR-{len(ncr_records) + 1:03d}"

    # Set initial status
    data["status"] = "open"

    # Notify Quality Manager if severity is critical
    notify_quality_manager(data)

    # Add new NCR to existing records
    ncr_records.append(data)

    # Save all records
    save_records(ncr_records)

    print("\nNCR created successfully.")

    return data        