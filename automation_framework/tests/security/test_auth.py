import pytest


def test_jwt_validation_mock(api_client):
    valid_login = api_client.post("auth/login", json={"username": "grid_admin", "password": "grid_secret"})
    assert valid_login.status_code == 200
    assert valid_login.json()["access_token"] == "grid-valid-token"

    login_response = api_client.post("auth/login", json={"username": "grid_admin", "password": "wrong"})
    assert login_response.status_code == 401

    token = "invalid.token.value"
    response = api_client.get("auth/protected")
    assert response.status_code == 401
    assert response.json()["detail"] == "Missing bearer token"

    protected_response = api_client.get(
        "auth/protected?token=" + token
    )
    assert protected_response.status_code == 403
    assert protected_response.json()["detail"] == "Invalid token"


def test_sql_injection_prevention(api_client):
    payload = {"username": "admin' OR '1'='1", "password": "anything"}
    response = api_client.post("auth/login", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Suspicious input detected"
