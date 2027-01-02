from app import create_app


def test_home_page():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"NCR & CAPA Management" in response.data
    assert client.get("/static/css/style.css").status_code == 200

def test_ncr_form_page():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    client = app.test_client()
    response = client.get("/ncrs")

    assert response.status_code == 200
    assert b'id="ncrForm"' in response.data
    assert client.get("/static/js/ncrs.js").status_code == 200

def test_containment_page():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    client = app.test_client()
    response = client.get("/containment")

    assert response.status_code == 200
    assert b'id="containmentForm"' in response.data
    assert client.get("/static/js/containment.js").status_code == 200  

def test_rca_page():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    client = app.test_client()
    response = client.get("/rca")

    assert response.status_code == 200
    assert b'id="rcaForm"' in response.data
    assert client.get("/static/js/rca.js").status_code == 200  

def test_rca_approval_page():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    client = app.test_client()
    response = client.get("/rca/approve")

    assert response.status_code == 200
    assert b'id="rcaApprovalForm"' in response.data
    assert client.get(
        "/static/js/rca_approval.js"
    ).status_code == 200    