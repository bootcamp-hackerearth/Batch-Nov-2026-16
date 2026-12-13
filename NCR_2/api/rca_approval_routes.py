
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from extensions import db
from intake.ncr import NCR
from rca.rca import RCA
from audit.log import TransitionLog


rca_approval_bp = Blueprint("rca_approval", __name__)


@rca_approval_bp.route(
    "/ncrs/<string:ncr_id>/rca/approve",
    methods=["POST"]
)
def approve_rca(ncr_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data.get("approver"):
        return jsonify({"error": "Approver is required"}), 422

    ncr = db.session.get(NCR, ncr_id)

    if not ncr:
        return jsonify({"error": "NCR not found"}), 404

    rca = db.session.get(RCA, ncr_id)

    if not rca:
        return jsonify({"error": "RCA does not exist for this NCR"}), 409

    approver = data["approver"]

    if approver == ncr.detected_by:
        return jsonify({
            "error": "The person who created the NCR cannot approve its RCA"
        }), 403

    if rca.approved_at is not None:
        return jsonify({"error": "RCA is already approved"}), 409

    try:
        rca.approved_by = approver
        rca.approved_at = datetime.now(timezone.utc).replace(tzinfo=None)

        log = TransitionLog(
            entity="ncr",
            entity_id=ncr.ncr_id,
            from_status=ncr.status,
            to_status=ncr.status,
            actor=approver
        )

        db.session.add(log)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to approve RCA"}), 500

    return jsonify({
        "message": "RCA approved successfully",
        "ncr_id": ncr_id,
        "approved_by": rca.approved_by,
        "approved_at": rca.approved_at.isoformat()
    }), 200
