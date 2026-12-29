from flask import Flask, render_template
from intake.ncr_routes import ncrs_bp
from containment.containment_route import containment_bp
from rca.rca_route import rca_bp
from rca.rca_approval_route import rca_approval_bp
from capa.capa_route import capa_bp
from capa.capa_implementation_route import capa_implementation_bp
from capa.capa_effectiveness_route import capa_effectiveness_bp
from lifecycle.ncr_closure_route import ncr_closure_bp
from repeats.repeat_report_route import repeat_report_bp

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/ncrs/new")
def ncr_form():
    return render_template("ncr_form.html")

@app.route("/containment")
def containment_page():
    return render_template("containment.html")

@app.route("/rca")
def rca_page():
    return render_template("rca.html")

@app.route("/rca/approve")
def rca_approval_page():
    return render_template("rca_approval.html")

@app.route("/capa")
def capa_page():
    return render_template("capa.html")

@app.route("/ncr/close")
def ncr_closure_page():
    return render_template("ncr_closure.html")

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