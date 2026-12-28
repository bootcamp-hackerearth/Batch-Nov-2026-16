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