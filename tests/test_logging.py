import json
import logging

from customer_support_ecommerce.core.logging import (
    JsonFormatter,
    RequestIdFilter,
    request_id_ctx,
)


def test_json_log_line_contains_request_id_and_fields() -> None:
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="hello %s",
        args=("world",),
        exc_info=None,
    )
    record.fields = {"latency_ms": 12.5}
    token = request_id_ctx.set("abc123")
    try:
        RequestIdFilter().filter(record)
    finally:
        request_id_ctx.reset(token)

    payload = json.loads(JsonFormatter().format(record))

    assert payload["msg"] == "hello world"
    assert payload["level"] == "INFO"
    assert payload["request_id"] == "abc123"
    assert payload["latency_ms"] == 12.5
