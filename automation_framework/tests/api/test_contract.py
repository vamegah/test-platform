def test_contract_order_response_shape(api_client):
    payload = {"request_id": "contract-1", "amount": 10}
    create_response = api_client.post("orders", json=payload)
    assert create_response.status_code == 201

    response = api_client.get("orders/contract-1")
    body = response.json()
    assert set(body.keys()) >= {"request_id", "status", "processed", "amount"}
    assert body["request_id"] == "contract-1"
    assert isinstance(body["processed"], bool)
