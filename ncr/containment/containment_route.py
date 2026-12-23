
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone, timedelta

from database import SessionLocal
from models import NCR, Containment
from config import (
    CRITICAL_CONTAINMENT_HOURS,
    MAJOR_CONTAINMENT_HOURS
)

containment_bp = Blueprint("containment", __name__)


@containment_bp.route(
    "/<ncr_id>/containment",
    methods=["POST"]
)
def record_containment(ncr_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    required_fields = ["action", "owner", "lot_hold"]

    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            return jsonify({
                "error": f"{field} is required"
            }), 400

    if not isinstance(data["lot_hold"], bool):
        return jsonify({
            "error": "lot_hold must be true or false"
        }), 400

    db = SessionLocal()

    try:
        # Find the NCR
        ncr = db.query(NCR).filter(
            NCR.ncr_id == ncr_id
        ).first()

        if not ncr:
            return jsonify({
                "error": "NCR not found"
            }), 404

        # Check whether a containment record already exists
        existing = db.query(Containment).filter(
            Containment.ncr_id == ncr_id
        ).first()

        if existing:
            return jsonify({
                "error": "Containment already recorded"
            }), 409

        # Calculate containment deadline
        deadline_hours = None

        if ncr.severity == "critical":
            deadline_hours = CRITICAL_CONTAINMENT_HOURS

        elif ncr.severity == "major":
            deadline_hours = MAJOR_CONTAINMENT_HOURS

        # Compare current time with the deadline
        now = datetime.now(timezone.utc)
        detected_at = ncr.detected_at

        # MySQL may return a timezone-naive datetime
        if detected_at.tzinfo is None:
            detected_at = detected_at.replace(tzinfo=timezone.utc)

        late = False

        if deadline_hours is not None:
            deadline = detected_at + timedelta(hours=deadline_hours)
            late = now > deadline

        # Automatically apply lot hold for critical NCRs
        if ncr.severity == "critical":
            lot_hold = True
        else:
            lot_hold = data["lot_hold"]

        # Create containment record
        containment = Containment(
            ncr_id=ncr_id,
            action=data["action"],
            owner=data["owner"],
            done_at=now,
            lot_hold=lot_hold
        )

        # Update NCR status
        ncr.status = "contained"

        db.add(containment)
        db.commit()

        # Late containment is saved but returns HTTP 422
        if late:
            return jsonify({
                "status": "contained",
                "late": True,
                "message": "Containment recorded after deadline"
            }), 422

        return jsonify({
            "status": "contained"
        }), 200

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Failed to record containment"
        }), 500

    finally:
        db.close()
