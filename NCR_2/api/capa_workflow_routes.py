
from datetime import datetime, timezone, timedelta

from flask import Blueprint, request, jsonify

from extensions import db
from capa.capa import CAPA


capa_workflow_bp = Blueprint("capa_workflow", __name__)

EFFECTIVENESS_DAYS = 90


# -------------------------------------------------
# 1. Mark CAPA as implemented
# -------------------------------------------------

@capa_workflow_bp.route(
    "/capa/<string:capa_id>/implement",
    methods=["POST"]
)
def implement_capa(capa_id):

    capa = db.session.get(CAPA, capa_id)

    if not capa:
        return jsonify({"error": "CAPA not found"}), 404

    if capa.status not in {"open", "in_progress"}:
        return jsonify({
            "error": "CAPA cannot be implemented in its current status"
        }), 409

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    capa.status = "implemented"
    capa.implemented_at = now
    capa.effectiveness_check_due = (
        now.date() + timedelta(days=EFFECTIVENESS_DAYS)
    )

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to update CAPA"}), 500

    return jsonify({
        "message": "CAPA marked as implemented successfully",
        "capa_id": capa.capa_id,
        "status": capa.status,
        "implemented_at": capa.implemented_at.isoformat(),
        "effectiveness_check_due": (
            capa.effectiveness_check_due.isoformat()
        )
    }), 200


# -------------------------------------------------
# 2. Record CAPA effectiveness
# -------------------------------------------------

@capa_workflow_bp.route(
    "/capa/<string:capa_id>/effectiveness",
    methods=["POST"]
)
def record_effectiveness(capa_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 422

    result = data.get("result")
    evidence_ref = data.get("evidence_ref")

    if result not in {"effective", "not_effective"}:
        return jsonify({
            "error": "Result must be effective or not_effective"
        }), 422

    capa = db.session.get(CAPA, capa_id)

    if not capa:
        return jsonify({"error": "CAPA not found"}), 404

    if capa.status != "implemented":
        return jsonify({
            "error": "CAPA must be implemented before effectiveness can be recorded"
        }), 409

    today = datetime.now(timezone.utc).date()

    if today < capa.effectiveness_check_due:
        return jsonify({
            "error": "Effectiveness check date has not been reached"
        }), 409

    capa.effectiveness_result = result
    capa.evidence_ref = evidence_ref

    if result == "effective":
        capa.status = "verified"
    else:
        capa.status = "in_progress"

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to record effectiveness"}), 500

    return jsonify({
        "message": "Effectiveness recorded successfully",
        "capa_id": capa.capa_id,
        "effectiveness_result": capa.effectiveness_result,
        "status": capa.status
    }), 200
