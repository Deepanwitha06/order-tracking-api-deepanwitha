"""
Module: middleware
Description: Request ID, request logging and processing time middleware.
"""

import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from tracking_api.request_context import request_id_context

logger = logging.getLogger(__name__)


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach request IDs, log requests and measure processing time."""

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID")
        print("INCOMING REQUEST ID:", request_id)

        if not request_id:
            request_id = f"req-{uuid.uuid4().hex[:8]}"

        token = request_id_context.set(request_id)
        start_time = time.perf_counter()

        try:
            response = await call_next(request)

            process_time_ms = (time.perf_counter() - start_time) * 1000

            logger.info(
                "%s %s %s %.2fms",
                request.method,
                request.url.path,
                response.status_code,
                process_time_ms,
            )

            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time-ms"] = f"{process_time_ms:.2f}"
            print("RESPONSE REQUEST ID:", response.headers.get("X-Request-ID"))
            return response

        finally:
            request_id_context.reset(token)
