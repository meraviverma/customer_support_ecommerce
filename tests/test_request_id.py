from fastapi.testclient import TestClient

from customer_support_ecommerce.main import create_app


def test_response_has_generated_request_id() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert len(response.headers["X-Request-ID"]) == 32


def test_valid_incoming_request_id_is_reused() -> None:
    client = TestClient(create_app())

    response = client.get("/health", headers={"X-Request-ID": "gateway-123"})

    assert response.headers["X-Request-ID"] == "gateway-123"


def test_unsafe_incoming_request_id_is_replaced() -> None:
    client = TestClient(create_app())

    response = client.get("/health", headers={"X-Request-ID": "bad id; DROP TABLE"})

    assert response.headers["X-Request-ID"] != "bad id; DROP TABLE"
    assert len(response.headers["X-Request-ID"]) == 32
