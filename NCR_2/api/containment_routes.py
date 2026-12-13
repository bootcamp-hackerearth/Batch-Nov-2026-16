
from datetime import datetime, timezone, timedelta

from flask import Blueprint, request, jsonify

from extensions import db
from intake.ncr import NCR
from containment.containment import Containment
from audit.log import TransitionLog


containment_bp = Blueprint("containment", __name__)

CRITICAL_CONTAINMENT_HOURS = 24
MAJOR_CONTAINMENT_HOURS = 72


@containment_bp.route("/ncrs/<string:ncr_id>/containment", methods=["POST"])
def create_containment(ncr_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 422

    required_fields = ["action", "owner"]

    if any(not data.get(field) for field in required_fields):
        return jsonify({
            "error": "Action and owner are required"
        }), 422

    ncr = db.session.get(NCR, ncr_id)

    if not ncr:
        return jsonify({"error": "NCR not found"}), 404

    existing = db.session.get(Containment, ncr_id)

    if existing:
        return jsonify({
            "error": "Containment already exists for this NCR"
        }), 409

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    detected_at = ncr.detected_at

    if detected_at.tzinfo is not None:
        detected_at = detected_at.replace(tzinfo=None)

    if ncr.severity == "critical":
        deadline = detected_at + timedelta(
            hours=CRITICAL_CONTAINMENT_HOURS
        )
    elif ncr.severity == "major":
        deadline = detected_at + timedelta(
            hours=MAJOR_CONTAINMENT_HOURS
        )
    else:
        deadline = None

    late = deadline is not None and now > deadline

    containment = Containment(
        ncr_id=ncr_id,
        action=data["action"],
        owner=data["owner"],
        done_at=now,
        lot_hold=data.get("lot_hold", False)
    )

    try:
        db.session.add(containment)

        if ncr.status == "open":
            old_status = ncr.status
            ncr.status = "contained"

            log = TransitionLog(
                entity="ncr",
                entity_id=ncr.ncr_id,
                from_status=old_status,
                to_status=ncr.status,
                actor=data.get("actor", data["owner"])
            )

            db.session.add(log)

        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to create containment"
        }), 500

    return jsonify({
        "message": "Containment recorded successfully",
        "ncr_id": ncr_id,
        "status": ncr.status,
        "late": late,
        "deadline": deadline.isoformat() if deadline else None
    }), 201
