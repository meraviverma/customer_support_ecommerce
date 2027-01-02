from fastapi import FastAPI
from fastapi.testclient import TestClient

from customer_support_ecommerce.core.errors import NotFoundError
from customer_support_ecommerce.main import create_app


def _app_with_test_routes() -> FastAPI:
    """The real app plus three routes that fail in different ways."""
    app = create_app()

    @app.get("/test/orders/{order_id}")
    async def get_order(order_id: str) -> dict[str, str]:
        raise NotFoundError(f"Order {order_id} not found.")

    @app.get("/test/items")
    async def list_items(limit: int) -> dict[str, int]:
        return {"limit": limit}

    @app.get("/test/boom")
    async def boom() -> dict[str, str]:
        raise RuntimeError("database password is hunter2")

    return app


def test_app_error_uses_standard_format() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/test/orders/A123")

    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "not_found"
    assert error["message"] == "Order A123 not found."
    assert error["request_id"] == response.headers["X-Request-ID"]


def test_invalid_input_returns_validation_error() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/test/items", params={"limit": "abc"})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert error["message"].startswith("query.limit")


def test_unknown_route_returns_not_found() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_unexpected_error_returns_safe_500() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/test/boom")

    assert response.status_code == 500
    error = response.json()["error"]
    assert error["code"] == "internal_error"
    assert "hunter2" not in response.text
    assert error["request_id"] == response.headers["X-Request-ID"]
