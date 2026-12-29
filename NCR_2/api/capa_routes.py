
from datetime import date, timedelta
import uuid

from flask import Blueprint, request, jsonify

from extensions import db
from intake.ncr import NCR
from rca.rca import RCA
from capa.capa import CAPA


capa_bp = Blueprint("capa", __name__)

ALLOWED_CAPA_TYPES = {"corrective", "preventive"}

CORRECTIVE_DUE_DAYS = 30
PREVENTIVE_DUE_DAYS = 60


@capa_bp.route("/ncrs/<string:ncr_id>/capa", methods=["POST"])
def create_capa(ncr_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 422

    required_fields = ["type", "action", "owner", "due_date"]

    missing_fields = [
        field for field in required_fields
        if data.get(field) is None or data.get(field) == ""
    ]

    if missing_fields:
        return jsonify({
            "error": "Missing required fields",
            "fields": missing_fields
        }), 422

    ncr = db.session.get(NCR, ncr_id)

    if not ncr:
        return jsonify({"error": "NCR not found"}), 404

    rca = db.session.get(RCA, ncr_id)

    if not rca:
        return jsonify({"error": "RCA does not exist"}), 422

    if not rca.approved_at:
        return jsonify({"error": "RCA must be approved before creating CAPA"}), 422

    action_type = data["type"]

    if action_type not in ALLOWED_CAPA_TYPES:
        return jsonify({"error": "Invalid CAPA type"}), 422

    try:
        due_date = date.fromisoformat(data["due_date"])
    except (ValueError, TypeError):
        return jsonify({
            "error": "Due date must use YYYY-MM-DD format"
        }), 422

    if due_date < date.today():
        return jsonify({"error": "Due date cannot be in the past"}), 422

    allowed_days = (
        CORRECTIVE_DUE_DAYS
        if action_type == "corrective"
        else PREVENTIVE_DUE_DAYS
    )

    latest_due_date = rca.approved_at.date() + timedelta(days=allowed_days)

    if due_date > latest_due_date:
        return jsonify({
            "error": f"{action_type.capitalize()} CAPA due date cannot exceed {allowed_days} days"
        }), 422

    capa = CAPA(
        capa_id=str(uuid.uuid4()),
        ncr_id=ncr_id,
        type=action_type,
        action=data["action"],
        owner=data["owner"],
        due_date=due_date,
        status="open",
        effectiveness_check_due=None
    )

    try:
        db.session.add(capa)

        if ncr.status == "contained":
            ncr.status = "investigating"

        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create CAPA"}), 500

    return jsonify({
        "message": "CAPA created successfully",
        "capa_id": capa.capa_id,
        "ncr_id": capa.ncr_id,
        "type": capa.type,
        "status": capa.status,
        "due_date": capa.due_date.isoformat(),
        "effectiveness_check_due": (
    capa.effectiveness_check_due.isoformat()
    if capa.effectiveness_check_due else None
)
    }), 201
