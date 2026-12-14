
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone, timedelta

from database import SessionLocal
from models import CAPA

capa_implementation_bp = Blueprint(
    "capa_implementation",
    __name__
)


@capa_implementation_bp.route(
    "/<capa_id>/implement",
    methods=["POST"]
)
def implement_capa(capa_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    implemented_at_value = data.get("implemented_at")

    if not isinstance(implemented_at_value, str) or not implemented_at_value.strip():
        return jsonify({
            "error": "implemented_at is required"
        }), 400

    try:
        implemented_at = datetime.fromisoformat(
            implemented_at_value.replace("Z", "+00:00")
        )
    except ValueError:
        return jsonify({
            "error": "implemented_at must be a valid ISO 8601 datetime"
        }), 400

    if implemented_at.tzinfo is None:
        implemented_at = implemented_at.replace(tzinfo=timezone.utc)

    evidence_ref = data.get("evidence_ref")

    if evidence_ref is not None and not isinstance(evidence_ref, str):
        return jsonify({
            "error": "evidence_ref must be a string or null"
        }), 400

    db = SessionLocal()

    try:
        capa = db.query(CAPA).filter(
            CAPA.capa_id == capa_id
        ).first()

        if not capa:
            return jsonify({
                "error": "CAPA not found"
            }), 404

        if capa.status not in ["open", "in_progress"]:
            return jsonify({
                "error": "CAPA cannot be implemented in its current status"
            }), 409

        effectiveness_check_due = (
            implemented_at.date() + timedelta(days=90)
        )

        capa.implemented_at = implemented_at
        capa.effectiveness_check_due = effectiveness_check_due
        capa.evidence_ref = evidence_ref
        capa.status = "implemented"

        db.commit()

        return jsonify({
            "effectiveness_check_due": effectiveness_check_due.isoformat()
        }), 200

    except SQLAlchemyError:
        db.rollback()
        return jsonify({
            "error": "Failed to implement CAPA"
        }), 500

    finally:
        db.close()
