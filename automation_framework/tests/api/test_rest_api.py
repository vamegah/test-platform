import pytest
from jsonschema import validate


def test_get_post(api_client):
    response = api_client.get("users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3
    assert data[0]["name"] == "Grid Operator"


def test_order_creation(api_client):
    payload = {"request_id": "api-create-1", "amount": 120.5}
    response = api_client.post("orders", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["request_id"] == payload["request_id"]
    assert body["status"] == "accepted"


def test_schema_validation(api_client):
    response = api_client.get("orders/api-create-1")
    schema = {
        "type": "object",
        "properties": {
            "request_id": {"type": "string"},
            "status": {"type": "string"},
            "processed": {"type": "boolean"},
        },
        "required": ["request_id", "status", "processed"],
    }
    validate(instance=response.json(), schema=schema)
