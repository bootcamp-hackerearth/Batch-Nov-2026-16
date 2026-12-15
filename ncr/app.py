from flask import Flask

from routes.ncr_routes import ncrs_bp
from routes.containment_route import containment_bp
from routes.rca_route import rca_bp
from routes.rca_approval_route import rca_approval_bp
from routes.capa_route import capa_bp
from routes.capa_implementation_route import capa_implementation_bp
from routes.capa_effectiveness_route import capa_effectiveness_bp
from routes.ncr_closure_route import ncr_closure_bp
from routes.repeat_report_route import repeat_report_bp

app = Flask(__name__)

app.register_blueprint(
    ncrs_bp,
    url_prefix="/api/v1/ncrs"
)

app.register_blueprint(
    containment_bp,
    url_prefix="/api/v1/ncrs"
)

app.register_blueprint(
    rca_bp,
    url_prefix="/api/v1/ncrs"
)

app.register_blueprint(
    rca_approval_bp,
    url_prefix="/api/v1/ncrs"
)

app.register_blueprint(
    capa_bp, 
    url_prefix="/api/v1/ncrs")

app.register_blueprint(
    capa_implementation_bp,
    url_prefix="/api/v1/capas"
)   

app.register_blueprint(
    capa_effectiveness_bp,
    url_prefix="/api/v1/capas"
)

app.register_blueprint(
    ncr_closure_bp,
    url_prefix="/api/v1/ncrs"
)

app.register_blueprint(
    repeat_report_bp,
    url_prefix="/api/v1/reports"
)

if __name__ == "__main__":
    app.run(debug=True)