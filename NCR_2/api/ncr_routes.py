
from flask import Blueprint, request, jsonify
from decimal import Decimal, InvalidOperation

from extensions import db
from intake.ncr import NCR
from containment.hold import LotHold
from notifications.notification import Notification


ncr_bp = Blueprint("ncr", __name__)

ALLOWED_SOURCES = {
    "incoming", "in_process", "final", "customer", "audit"
}

ALLOWED_SEVERITIES = {"minor", "major", "critical"}


@ncr_bp.route("/ncrs", methods=["POST"])
def create_ncr():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 422

    required_fields = [
        "source",
        "item_id",
        "quantity",
        "severity",
        "description",
        "detected_by"
    ]

    missing_fields = [
        field for field in required_fields
        if data.get(field) is None or data.get(field) == ""
    ]

    if missing_fields:
        return jsonify({
            "error": "Missing required fields",
            "fields": missing_fields
        }), 422

    source = data["source"]
    severity = data["severity"]

    if source not in ALLOWED_SOURCES:
        return jsonify({"error": "Invalid NCR source"}), 422

    if severity not in ALLOWED_SEVERITIES:
        return jsonify({"error": "Invalid NCR severity"}), 422

    if source == "final" and not data.get("lot_id") and not data.get("serial_no"):
        return jsonify({
            "error": "Final inspection NCR requires lot_id or serial_no"
        }), 422

    try:
        quantity = Decimal(str(data["quantity"]))
        if not quantity.is_finite() or quantity <= 0:
            raise InvalidOperation
    except (InvalidOperation, ValueError, TypeError):
        return jsonify({"error": "Quantity must be a positive number"}), 422

    ncr = NCR(
        source=source,
        item_id=data["item_id"],
        lot_id=data.get("lot_id"),
        serial_no=data.get("serial_no"),
        quantity=quantity,
        severity=severity,
        description=data["description"],
        detected_by=data["detected_by"]
    )

    try:
        db.session.add(ncr)
        db.session.flush()

        if severity == "critical":
            hold = LotHold(
                ncr_id=ncr.ncr_id,
                lot_id=ncr.lot_id,
                item_id=ncr.item_id,
                reason="Automatic hold due to critical NCR"
            )

            notification = Notification(
                ncr_id=ncr.ncr_id,
                recipient="Quality_Manager",
                message=(
                    f"Critical NCR created for item {ncr.item_id}. "
                    f"Lot ID: {ncr.lot_id or 'Not specified'}. "
                    "Immediate attention required."
                )
            )

            db.session.add(hold)
            db.session.add(notification)

        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create NCR"}), 500

    return jsonify({
        "message": "NCR created successfully",
        "ncr_id": ncr.ncr_id,
        "source": ncr.source,
        "item_id": ncr.item_id,
        "severity": ncr.severity,
        "status": ncr.status,
        "automatic_lot_hold": severity == "critical",
        "notification_sent": severity == "critical"
    }), 201
