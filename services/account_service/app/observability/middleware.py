import logging
import time
from collections import Counter
from contextvars import ContextVar
from uuid import uuid4

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")
requests_total: Counter[tuple[str, str, int]] = Counter()
request_seconds: Counter[tuple[str, str]] = Counter()


def configure_logging() -> None:
    old_factory = logging.getLogRecordFactory()

    def record_factory(*args, **kwargs):
        record = old_factory(*args, **kwargs)
        record.request_id = request_id_ctx.get()
        return record

    logging.setLogRecordFactory(record_factory)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [account-service,%(request_id)s] %(name)s - %(message)s",
    )


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-Id") or str(uuid4())
        token = request_id_ctx.set(request_id)
        start = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            elapsed = time.perf_counter() - start
            path = request.url.path
            method = request.method
            requests_total[(method, path, status_code)] += 1
            request_seconds[(method, path)] += elapsed
            logging.getLogger("http").info(
                "request_completed method=%s path=%s status=%s duration_ms=%.2f",
                method,
                path,
                status_code,
                elapsed * 1000,
            )
            if "response" in locals():
                response.headers["X-Request-Id"] = request_id
            request_id_ctx.reset(token)


def metrics_response() -> Response:
    lines = [
        "# HELP nextpix_http_requests_total Total HTTP requests.",
        "# TYPE nextpix_http_requests_total counter",
    ]
    for (method, path, status), value in requests_total.items():
        lines.append(
            "nextpix_http_requests_total"
            f'{{method="{method}",path="{path}",status="{status}"}} {value}'
        )
    lines.extend(
        [
            "# HELP nextpix_http_request_duration_seconds_total Total request duration.",
            "# TYPE nextpix_http_request_duration_seconds_total counter",
        ]
    )
    for (method, path), value in request_seconds.items():
        lines.append(
            "nextpix_http_request_duration_seconds_total"
            f'{{method="{method}",path="{path}"}} {value}'
        )
    return Response("\n".join(lines) + "\n", media_type="text/plain; version=0.0.4")
