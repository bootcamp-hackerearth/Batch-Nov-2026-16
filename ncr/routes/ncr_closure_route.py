from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone

from database import SessionLocal
from models import NCR, Containment, RCA, CAPA, User, TransitionLog


ncr_closure_bp = Blueprint(
    "ncr_closure",
    __name__
)


@ncr_closure_bp.route(
    "/<ncr_id>/close",
    methods=["POST"]
)
def close_ncr(ncr_id):

    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    closing_note = data.get("closing_note")
    actor_id = data.get("actor_id")

    if not isinstance(closing_note, str) or not closing_note.strip():
        return jsonify({
            "error": "closing_note is required"
        }), 400

    if not isinstance(actor_id, str) or not actor_id.strip():
        return jsonify({
            "error": "actor_id is required"
        }), 400

    closing_note = closing_note.strip()
    actor_id = actor_id.strip()

    db = SessionLocal()

    try:
        # Find NCR
        ncr = db.query(NCR).filter(
            NCR.ncr_id == ncr_id
        ).first()

        if not ncr:
            return jsonify({
                "error": "NCR not found"
            }), 404

        # Verify actor
        actor = db.query(User).filter(
            User.user_id == actor_id
        ).first()

        if not actor:
            return jsonify({
                "error": "Actor not found"
            }), 404

        # Only Quality Manager can close NCR
        if actor.role != "quality_manager":
            return jsonify({
                "error": "Only a quality manager can close NCR"
            }), 403

        # NCR must be in verifying status
        if ncr.status != "verifying":
            return jsonify({
                "error": "NCR must be in verifying status before closure"
            }), 409

        # Check containment completion
        containment = db.query(Containment).filter(
            Containment.ncr_id == ncr_id
        ).first()

        if not containment or containment.done_at is None:
            return jsonify({
                "error": "Containment is not complete"
            }), 422

        # Check RCA approval
        rca = db.query(RCA).filter(
            RCA.ncr_id == ncr_id
        ).first()

        if not rca or not rca.approved_by or not rca.approved_at:
            return jsonify({
                "error": "RCA is not approved"
            }), 422

        # Check all CAPAs
        capas = db.query(CAPA).filter(
            CAPA.ncr_id == ncr_id
        ).all()

        if not capas:
            return jsonify({
                "error": "No CAPAs found for this NCR"
            }), 422

        for capa in capas:
            if (
                capa.status != "verified"
                or capa.effectiveness_result != "effective"
            ):
                return jsonify({
                    "error": "All CAPAs must be verified effective before closure"
                }), 422

        # Save closing note
        ncr.closing_note = closing_note

        # Record transition
        transition = TransitionLog(
            entity="ncr",
            entity_id=ncr_id,
            from_status=ncr.status,
            to_status="closed",
            actor=actor_id,
            at=datetime.now(timezone.utc)
        )

        db.add(transition)

        # Update NCR status
        ncr.status = "closed"

        db.commit()

        return jsonify({
            "status": "closed"
        }), 200

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Failed to close NCR"
        }), 500

    finally:
        db.close()
