from flask import Blueprint, current_app, request
from ncr.intake.ncr import create_ncr, validate_ncr

ncr_bp = Blueprint("ncrs", __name__, url_prefix="/api/v1")

@ncr_bp.post("/ncrs")
def post_ncr():
    data = request.get_json()
    error = validate_ncr(data)
    if error:
        return {"error": error}, 422

    ncr_id = create_ncr(data, current_app.config["DATABASE_URL"])
    return {"ncr_id": str(ncr_id), "status": "open"}, 201