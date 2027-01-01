from flask import Blueprint, Response, current_app, request
from ncr.audit.report import audit_csv, audit_history, audit_report
from ncr.config import REPEAT_WINDOW_DAYS
from ncr.capa.capa import add_capa, implement_capa, validate_capa
from ncr.capa.effectiveness import record_effectiveness
from ncr.containment.containment import record_containment, validate_containment
from ncr.exceptions import (
    CAPAValidationError, ClosureError, ContainmentValidationError, IntakeValidationError,
    RCAValidationError, ReportError,
)
from ncr.intake.ncr import create_ncr, validate_ncr
from ncr.items import list_items
from ncr.lifecycle.transitions import close_ncr
from ncr.notifications import get_notifications, mark_notifications
from ncr.users import user_directory
from ncr.validation import clean_input
from ncr.repeats.detect import repeat_report
from ncr.reports import capa_report, containment_report, list_ncrs, ncr_count, overdue_report, rca_report, register_report
from ncr.rca.rca import approve_rca, save_rca, validate_rca, validate_rca_approval

ncr_bp = Blueprint("ncrs", __name__, url_prefix="/api/v1")

@ncr_bp.get("/users")
def get_users():
    return user_directory(current_app.config["DB_NAME"])

@ncr_bp.post("/notifications/read")
def update_inbox():
    mark_notifications(current_app.config["DB_NAME"], clean_input(request.get_json()))
    return {"status": "ok"}

@ncr_bp.get("/items")
def get_items():
    return list_items(current_app.config["DB_NAME"]), 200

@ncr_bp.get("/ncrs")
def get_ncrs():
    return list_ncrs(current_app.config["DB_NAME"]), 200

@ncr_bp.post("/ncrs")
def post_ncr():
    data = clean_input(request.get_json())
    error = validate_ncr(data)
    if error:
        raise IntakeValidationError(error)

    ncr_id = create_ncr(data, current_app.config["DB_NAME"])
    return {"ncr_id": str(ncr_id), "status": "open"}, 201

@ncr_bp.post("/ncrs/<uuid:ncr_id>/containment")
def post_containment(ncr_id):
    data = clean_input(request.get_json())
    error = validate_containment(data)
    if error:
        raise ContainmentValidationError(error)

    late = record_containment(ncr_id.hex, data, current_app.config["DB_NAME"])
    if late:
        return {"status": "contained", "late": True}, 422
    return {"status": "contained"}, 200

@ncr_bp.post("/ncrs/<uuid:ncr_id>/rca")
def post_rca(ncr_id):
    data = clean_input(request.get_json())
    error = validate_rca(data)
    if error:
        raise RCAValidationError(error)

    save_rca(ncr_id.hex, data, current_app.config["DB_NAME"])
    return {"status": "investigating"}, 201

@ncr_bp.post("/ncrs/<uuid:ncr_id>/rca/approve")
def post_approve_rca(ncr_id):
    data = clean_input(request.get_json())
    error = validate_rca_approval(data)
    if error:
        raise RCAValidationError(error)

    status = approve_rca(ncr_id.hex, data, current_app.config["DB_NAME"])
    return {"status": status}, 200

@ncr_bp.post("/ncrs/<uuid:ncr_id>/capas")
def post_capa(ncr_id):
    data = clean_input(request.get_json())
    error = validate_capa(data)
    if error:
        raise CAPAValidationError(error)

    capa_id = add_capa(ncr_id.hex, data, current_app.config["DB_NAME"])
    return {"capa_id": str(capa_id)}, 201

@ncr_bp.post("/capas/<uuid:capa_id>/implement")
def post_implement_capa(capa_id):
    data = clean_input(request.get_json())
    check_due = implement_capa(capa_id.hex, data, current_app.config["DB_NAME"])
    return {"effectiveness_check_due": check_due.isoformat()}, 200

@ncr_bp.post("/capas/<uuid:capa_id>/effectiveness")
def post_effectiveness(capa_id):
    data = clean_input(request.get_json())
    status = record_effectiveness(capa_id.hex, data, current_app.config["DB_NAME"])
    return {"status": status}, 200

@ncr_bp.post("/ncrs/<uuid:ncr_id>/close")
def post_close(ncr_id):
    data = clean_input(request.get_json())
    if not isinstance(data, dict):
        raise ClosureError("Expected a JSON object.")
    close_ncr(ncr_id.hex, data.get("actor_id"), data.get("closing_note"), current_app.config["DB_NAME"])
    return {"status": "closed"}, 200

@ncr_bp.get("/reports/register")
def get_register():
    return register_report(current_app.config["DB_NAME"])

@ncr_bp.get("/reports/ncr-count")
def get_ncr_count():
    return ncr_count(current_app.config["DB_NAME"]), 200

@ncr_bp.get("/reports/containment")
def get_containment_report():
    view = request.args.get("view", "pending")
    if view not in ("pending", "history"):
        return {"error": "Choose pending or history.", "code": "INVALID_VIEW"}, 400
    return containment_report(current_app.config["DB_NAME"], view), 200

@ncr_bp.get("/reports/rca")
def get_rca_report():
    return rca_report(current_app.config["DB_NAME"]), 200

@ncr_bp.get("/reports/capa")
def get_capa_report():
    return capa_report(current_app.config["DB_NAME"]), 200

@ncr_bp.get("/reports/audit")
def get_audit_report():
    return audit_report(current_app.config["DB_NAME"], request.args)

@ncr_bp.get("/reports/audit/<uuid:ncr_id>")
def get_audit_history(ncr_id):
    return audit_history(current_app.config["DB_NAME"], ncr_id.hex)

@ncr_bp.get("/reports/audit.csv")
def export_audit_report():
    return Response(audit_csv(current_app.config["DB_NAME"], request.args), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=audit-log.csv"})

@ncr_bp.get("/reports/repeats")
def get_repeats():
    days = request.args.get("days", str(REPEAT_WINDOW_DAYS))
    if not days.isascii() or not days.isdecimal() or len(days) > 7 or int(days) < 1:
        raise ReportError("days must be a positive number of days.")
    return repeat_report(current_app.config["DB_NAME"], int(days)), 200

@ncr_bp.get("/reports/overdue")
def get_overdue():
    return overdue_report(current_app.config["DB_NAME"]), 200

@ncr_bp.get("/notifications")
def inbox():
    return get_notifications(current_app.config["DB_NAME"], request.args.get("actor_id")), 200
