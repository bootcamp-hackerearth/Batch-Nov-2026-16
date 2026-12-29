
from datetime import datetime, timezone, timedelta

from flask import Blueprint, request, jsonify

from extensions import db
from capa.capa import CAPA
from audit.log import TransitionLog
from notifications.notification import Notification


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

    old_status = capa.status

    try:
        capa.status = "implemented"
        capa.implemented_at = now
        capa.effectiveness_check_due = (
            now.date() + timedelta(days=EFFECTIVENESS_DAYS)
        )

        log = TransitionLog(
            entity="capa",
            entity_id=capa.capa_id,
            from_status=old_status,
            to_status=capa.status,
            actor=request.get_json(silent=True, force=False) and
                  request.get_json(silent=True).get("actor", capa.owner)
                  or capa.owner
        )

        db.session.add(log)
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
    if capa.effectiveness_check_due is None:
        return jsonify({
            "error": "Effectiveness check date is not scheduled"
    }), 409

    if today < capa.effectiveness_check_due:
        return jsonify({
            "error": "Effectiveness check date has not been reached"
        }), 409

    old_status = capa.status

    try:
        capa.effectiveness_result = result
        capa.evidence_ref = evidence_ref

        if result == "effective":
            capa.status = "verified"
        else:
            capa.status = "in_progress"

        log = TransitionLog(
            entity="capa",
            entity_id=capa.capa_id,
            from_status=old_status,
            to_status=capa.status,
            actor=data.get("actor", capa.owner)
        )

        db.session.add(log)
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


# -------------------------------------------------
# 3. Get CAPA effectiveness reminders
# -------------------------------------------------

@capa_workflow_bp.route(
    "/capas/effectiveness/reminders",
    methods=["GET"]
)
def get_effectiveness_reminders():

    today = datetime.now(timezone.utc).date()

    pending_capas = CAPA.query.filter(
        CAPA.status == "implemented",
        CAPA.effectiveness_check_due <= today,
        CAPA.effectiveness_result.is_(None)
    ).all()

    reminders = []

    for capa in pending_capas:
        reminders.append({
            "capa_id": capa.capa_id,
            "ncr_id": capa.ncr_id,
            "owner": capa.owner,
            "effectiveness_check_due": (
                capa.effectiveness_check_due.isoformat()
            ),
            "message": "CAPA effectiveness check is due"
        })

    return jsonify({
        "total_reminders": len(reminders),
        "reminders": reminders
    }), 200


# -------------------------------------------------
# 4. Escalate overdue CAPAs
# -------------------------------------------------

@capa_workflow_bp.route(
    "/capas/overdue/escalations",
    methods=["GET"]
)
def escalate_overdue_capas():

    today = datetime.now(timezone.utc).date()

    overdue_capas = CAPA.query.filter(
        CAPA.due_date < today,
        CAPA.status.in_(["open", "in_progress"])
    ).all()

    escalated = []

    try:
        for capa in overdue_capas:

            message = (
                f"CAPA {capa.capa_id} for NCR {capa.ncr_id} "
                "is overdue. Immediate attention required."
            )

            existing = Notification.query.filter_by(
                ncr_id=capa.ncr_id,
                recipient="Quality_Manager",
                message=message
            ).first()

            if not existing:
                notification = Notification(
                    ncr_id=capa.ncr_id,
                    recipient="Quality_Manager",
                    message=message
                )
                db.session.add(notification)

            escalated.append({
                "capa_id": capa.capa_id,
                "ncr_id": capa.ncr_id,
                "owner": capa.owner,
                "due_date": capa.due_date.isoformat(),
                "status": capa.status
            })

        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to escalate overdue CAPAs"
        }), 500

    return jsonify({
        "total_overdue_capas": len(escalated),
        "escalated_to": "Quality_Manager",
        "overdue_capas": escalated
    }), 200
