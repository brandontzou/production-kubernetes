from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/lab/health")
    assert response.status_code == 200
    body = response.json()
    assert "time" in body


def test_hello_endpoint_with_name():
    response = client.get("/lab/hello?name=Brandon")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello Brandon"}


def test_hello_endpoint_missing_name():
    response = client.get("/lab/hello")
    assert response.status_code == 422  # validation error from FastAPI


def test_root_endpoint_not_found():
    response = client.get("/")
    assert response.status_code == 404


def test_docs_endpoint():
    response = client.get("/lab/docs")
    assert response.status_code == 200


def test_openapi_endpoint():
    response = client.get("/lab/openapi.json")
    assert response.status_code == 200
    assert "openapi" in response.json()