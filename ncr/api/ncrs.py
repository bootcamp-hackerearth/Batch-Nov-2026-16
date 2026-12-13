from flask import Blueprint, current_app, request
from ncr.capa.capa import add_capa, implement_capa, validate_capa
from ncr.capa.effectiveness import record_effectiveness
from ncr.containment.containment import record_containment, validate_containment
from ncr.exceptions import (
    CAPAValidationError, ContainmentValidationError, IntakeValidationError, RCAValidationError,
)
from ncr.intake.ncr import create_ncr, validate_ncr
from ncr.rca.rca import approve_rca, save_rca, validate_rca, validate_rca_approval

ncr_bp = Blueprint("ncrs", __name__, url_prefix="/api/v1")

@ncr_bp.post("/ncrs")
def post_ncr():
    data = request.get_json()
    error = validate_ncr(data)
    if error:
        raise IntakeValidationError(error)

    ncr_id = create_ncr(data, current_app.config["DATABASE_URL"])
    return {"ncr_id": str(ncr_id), "status": "open"}, 201

@ncr_bp.post("/ncrs/<uuid:ncr_id>/containment")
def post_containment(ncr_id):
    data = request.get_json()
    error = validate_containment(data)
    if error:
        raise ContainmentValidationError(error)

    late = record_containment(ncr_id.hex, data, current_app.config["DATABASE_URL"])
    if late:
        return {"status": "contained", "late": True}, 422
    return {"status": "contained"}, 200

@ncr_bp.post("/ncrs/<uuid:ncr_id>/rca")
def post_rca(ncr_id):
    data = request.get_json()
    error = validate_rca(data)
    if error:
        raise RCAValidationError(error)

    save_rca(ncr_id.hex, data, current_app.config["DATABASE_URL"])
    return {"status": "investigating"}, 201

@ncr_bp.post("/ncrs/<uuid:ncr_id>/rca/approve")
def post_approve_rca(ncr_id):
    data = request.get_json()
    error = validate_rca_approval(data)
    if error:
        raise RCAValidationError(error)

    status = approve_rca(ncr_id.hex, data, current_app.config["DATABASE_URL"])
    return {"status": status}, 200

@ncr_bp.post("/ncrs/<uuid:ncr_id>/capas")
def post_capa(ncr_id):
    data = request.get_json()
    error = validate_capa(data)
    if error:
        raise CAPAValidationError(error)

    capa_id = add_capa(ncr_id.hex, data, current_app.config["DATABASE_URL"])
    return {"capa_id": str(capa_id)}, 201

@ncr_bp.post("/capas/<uuid:capa_id>/implement")
def post_implement_capa(capa_id):
    data = request.get_json()
    check_due = implement_capa(capa_id.hex, data, current_app.config["DATABASE_URL"])
    return {"effectiveness_check_due": check_due.isoformat()}, 200

@ncr_bp.post("/capas/<uuid:capa_id>/effectiveness")
def post_effectiveness(capa_id):
    data = request.get_json()
    status = record_effectiveness(capa_id.hex, data, current_app.config["DATABASE_URL"])
    return {"status": status}, 200