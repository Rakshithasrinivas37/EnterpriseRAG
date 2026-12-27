import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import Settings, get_settings
from backend.app.main import create_app


@pytest.fixture
def client():
    """Create an isolated test client."""

    settings = Settings(
        _env_file=None,
        app_name="EnterpriseRAG",
        app_version="0.1.0",
        api_v1_prefix="/api/v1",
        environment="testing",
        debug=False,
    )

    get_settings.cache_clear()

    application = create_app(settings)
    application.dependency_overrides[get_settings] = lambda: settings

    with TestClient(application) as test_client:
        yield test_client

    application.dependency_overrides.clear()
    get_settings.cache_clear()


def test_health_check_status_code(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200


def test_health_check_response(client):
    response = client.get("/api/v1/health")

    assert response.json() == {
        "status": "healthy",
        "service": "EnterpriseRAG",
        "version": "0.1.0",
    }


def test_health_check_content_type(client):
    response = client.get("/api/v1/health")

    assert response.headers["content-type"] == "application/json"


def test_health_check_unsupported_method(client):
    response = client.post("/api/v1/health")

    assert response.status_code == 405


def test_unknown_endpoint(client):
    response = client.get("/api/v1/unknown")

    assert response.status_code == 404


def test_health_check_custom_settings(client):
    custom_settings = Settings(
        _env_file=None,
        app_name="EnterpriseRAG-Test",
        app_version="2.0.0",
    )

    client.app.dependency_overrides[get_settings] = lambda: custom_settings

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "EnterpriseRAG-Test",
        "version": "2.0.0",
    }


def test_health_endpoint_registered(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]
    assert "get" in response.json()["paths"]["/api/v1/health"]
