import pytest
from app import app


@pytest.fixture(autouse=True)
def configure_app():
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    return app


def test_index_page_loads():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Usuario" in response.data


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/healthz")
    assert response.status_code == 200
    assert b"ok" in response.data


def test_protected_route_redirects_without_verification():
    client = app.test_client()
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/captcha_" in response.headers["Location"]
