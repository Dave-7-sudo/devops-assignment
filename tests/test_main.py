from fastapi.testclient import TestClient

from app.main import APP_NAME, APP_VERSION, app

client = TestClient(app)


def test_welcome():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to DevOps Demo API",
        "version": APP_VERSION,
    }


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_info(monkeypatch):
    monkeypatch.delenv("APP_ENVIRONMENT", raising=False)
    response = client.get("/info")

    assert response.status_code == 200
    assert response.json() == {
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": "development",
    }
