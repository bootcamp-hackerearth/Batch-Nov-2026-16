
from flask import Blueprint, request, jsonify

from extensions import db
from intake.ncr import NCR
from rca.rca import RCA
from capa.capa import CAPA
from audit.log import TransitionLog


closure_bp = Blueprint("closure", __name__)


@closure_bp.route(
    "/ncrs/<string:ncr_id>/close",
    methods=["POST"]
)
def close_ncr(ncr_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 422

    actor = data.get("actor")

    if not actor:
        return jsonify({
            "error": "Actor is required"
        }), 422

    # Only Quality Manager can close an NCR
    if actor != "Quality_Manager":
        return jsonify({
            "error": "Only Quality Manager can close an NCR"
        }), 403

    # Find NCR
    ncr = db.session.get(NCR, ncr_id)

    if not ncr:
        return jsonify({
            "error": "NCR not found"
        }), 404

    # RCA must exist
    rca = db.session.get(RCA, ncr_id)

    if not rca:
        return jsonify({
            "error": "Cannot close NCR without RCA"
        }), 422

    # All CAPAs must be verified
    capas = CAPA.query.filter_by(ncr_id=ncr_id).all()

    if not capas:
        return jsonify({
            "error": "Cannot close NCR without CAPA"
        }), 422

    if any(capa.status != "verified" for capa in capas):
        return jsonify({
            "error": "All CAPAs must be verified before closing NCR"
        }), 422

    # NCR must be in verifying status
    if ncr.status != "verifying":
        return jsonify({
            "error": "NCR must be in verifying status before closure"
        }), 409

    old_status = ncr.status

    ncr.status = "closed"

    # Record the status transition
    transition = TransitionLog(
        entity="ncr",
        entity_id=ncr.ncr_id,
        from_status=old_status,
        to_status="closed",
        actor=actor
    )

    db.session.add(transition)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to close NCR"
        }), 500

    return jsonify({
        "message": "NCR closed successfully",
        "ncr_id": ncr.ncr_id,
        "status": ncr.status
    }), 200
