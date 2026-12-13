
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import date
from uuid import uuid4

from database import SessionLocal
from models import NCR, RCA, CAPA

capa_bp = Blueprint("capa", __name__)

ALLOWED_TYPES = ["corrective", "preventive"]


@capa_bp.route("/<ncr_id>/capas", methods=["POST"])
def add_capa(ncr_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    required_fields = ["type", "action", "owner", "due_date"]

    for field in required_fields:
        if field not in data or data[field] is None or data[field] == "":
            return jsonify({"error": f"{field} is required"}), 400

    if data["type"] not in ALLOWED_TYPES:
        return jsonify({
            "error": "type must be corrective or preventive"
        }), 422

    for field in ["action", "owner"]:
        if not isinstance(data[field], str) or not data[field].strip():
            return jsonify({
                "error": f"{field} must be a non-empty string"
            }), 422

    try:
        due_date = date.fromisoformat(data["due_date"])
    except (ValueError, TypeError):
        return jsonify({
            "error": "due_date must be a valid date in YYYY-MM-DD format"
        }), 400

    db = SessionLocal()

    try:
        ncr = db.query(NCR).filter(
            NCR.ncr_id == ncr_id
        ).first()

        if not ncr:
            return jsonify({"error": "NCR not found"}), 404

        rca = db.query(RCA).filter(
            RCA.ncr_id == ncr_id
        ).first()

        if not rca:
            return jsonify({"error": "RCA not found"}), 409

        if not rca.approved_at:
            return jsonify({"error": "RCA must be approved before adding CAPA"}), 409

        approval_date = rca.approved_at.date()

        allowed_days = (
            30 if data["type"] == "corrective" else 60
        )

        latest_due_date = approval_date.fromordinal(
            approval_date.toordinal() + allowed_days
        )

        if due_date > latest_due_date:
            return jsonify({
                "error": (
                    f"{data['type']} CAPA due_date cannot be "
                    f"more than {allowed_days} days after RCA approval"
                )
            }), 422

        capa_id = str(uuid4())

        capa = CAPA(
            capa_id=capa_id,
            ncr_id=ncr_id,
            type=data["type"],
            action=data["action"].strip(),
            owner=data["owner"].strip(),
            due_date=due_date,
            status="open",
            implemented_at=None,
            effectiveness_check_due=None,
            effectiveness_result=None,
            evidence_ref=None
        )

        db.add(capa)
        db.commit()

        return jsonify({"capa_id": capa_id}), 201

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Failed to create CAPA"}), 500

    finally:
        db.close()
