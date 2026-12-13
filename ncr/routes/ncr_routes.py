
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
from uuid import uuid4

from database import SessionLocal
from models import NCR


ncrs_bp = Blueprint("ncrs", __name__)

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


@ncrs_bp.route("", methods=["POST"])
def create_ncr():
    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    # Validate required fields
    required_fields = [
        "source",
        "item_id",
        "quantity",
        "severity",
        "description",
        "detected_by"
    ]

    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            return jsonify({"error": f"{field} is required"}), 400

    # Validate source
    if data["source"] not in ALLOWED_SOURCES:
        return jsonify({"error": "Invalid NCR source"}), 400

    # Validate severity
    if data["severity"] not in ALLOWED_SEVERITIES:
        return jsonify({"error": "Invalid NCR severity"}), 400

    # For final inspection, lot_id or serial_no is mandatory
    if data["source"] == "final":
        if not data.get("lot_id") and not data.get("serial_no"):
            return jsonify({
                "error": "Either lot_id or serial_no is required for final source"
            }), 422

    # Validate quantity
    try:
        quantity = Decimal(str(data["quantity"]))

        if not quantity.is_finite() or quantity <= 0:
            raise ValueError

    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "error": "quantity must be a positive number"
        }), 400

    # Create NCR record
    ncr = NCR(
        ncr_id=str(uuid4()),
        source=data["source"],
        item_id=data["item_id"],
        lot_id=data.get("lot_id"),
        serial_no=data.get("serial_no"),
        quantity=quantity,
        severity=data["severity"],
        description=data["description"],
        status="open",
        repeat_flag=False,
        detected_at=datetime.now(timezone.utc),
        detected_by=data["detected_by"]
    )

    # Save record in MySQL
    db = SessionLocal()

    try:
        db.add(ncr)
        db.commit()

        return jsonify({
            "ncr_id": ncr.ncr_id,
            "status": ncr.status
        }), 201

    except SQLAlchemyError:
        db.rollback()
        return jsonify({
            "error": "Failed to create NCR"
        }), 500

    finally:
        db.close()
