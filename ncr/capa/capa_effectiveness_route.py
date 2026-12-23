
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import date, datetime, timezone

from database import SessionLocal
from models import CAPA, NCR, TransitionLog


capa_effectiveness_bp = Blueprint(
    "capa_effectiveness",
    __name__
)

ALLOWED_NCR_TRANSITIONS = {
    "open": ["contained"],
    "contained": ["investigating"],
    "investigating": ["capa_open"],
    "capa_open": ["verifying"],
    "verifying": ["closed", "investigating"]
}


@capa_effectiveness_bp.route(
    "/<capa_id>/effectiveness",
    methods=["POST"]
)
def record_effectiveness(capa_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    result = data.get("result")

    # Validate effectiveness result
    if result not in ["effective", "not_effective"]:
        return jsonify({
            "error": "result must be effective or not_effective"
        }), 422

    # F-05 requires supporting evidence
    evidence_ref = data.get("evidence_ref")

    if not isinstance(evidence_ref, str) or not evidence_ref.strip():
        return jsonify({
            "error": "evidence_ref is required"
        }), 400

    db = SessionLocal()

    try:
        # Find CAPA
        capa = db.query(CAPA).filter(
            CAPA.capa_id == capa_id
        ).first()

        if not capa:
            return jsonify({"error": "CAPA not found"}), 404

        # Effectiveness can only be checked after implementation
        if (
            capa.status != "implemented"
            or capa.effectiveness_check_due is None
        ):
            return jsonify({
                "error": "CAPA is not ready for effectiveness verification"
            }), 409

        # Check whether the effectiveness date has arrived
        if date.today() < capa.effectiveness_check_due:
            return jsonify({
                "error": "Effectiveness check date has not been reached"
            }), 409

        # Find associated NCR
        ncr = db.query(NCR).filter(
            NCR.ncr_id == capa.ncr_id
        ).first()

        if not ncr:
            return jsonify({"error": "Associated NCR not found"}), 404

        # Save effectiveness result and evidence
        capa.effectiveness_result = result
        capa.evidence_ref = evidence_ref

        actor = capa.owner
        current_time = datetime.now(timezone.utc)

        if result == "effective":

            # CAPA: implemented -> verified
            old_status = capa.status
            new_status = "verified"

            capa.status = new_status

            db.add(TransitionLog(
                entity="capa",
                entity_id=capa.capa_id,
                from_status=old_status,
                to_status=new_status,
                actor=actor,
                at=current_time
            ))

            response_status = "verified"

        else:

            # NCR: verifying -> investigating
            old_status = ncr.status
            new_status = "investigating"

            if new_status not in ALLOWED_NCR_TRANSITIONS.get(
                old_status, []
            ):
                return jsonify({
                    "error": (
                        f"Invalid NCR transition: "
                        f"{old_status} to {new_status}"
                    )
                }), 409

            ncr.status = new_status

            db.add(TransitionLog(
                entity="ncr",
                entity_id=ncr.ncr_id,
                from_status=old_status,
                to_status=new_status,
                actor=actor,
                at=current_time
            ))

            response_status = "investigating"

        db.commit()

        return jsonify({
            "status": response_status
        }), 200

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Failed to record effectiveness"
        }), 500

    finally:
        db.close()
