"""
Module: logging_config
Description: Adds request IDs to log records.
"""

import logging

from tracking_api.request_context import request_id_context


class RequestIDFilter(logging.Filter):
    """Attach the current request ID to every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_context.get()
        return True


def configure_logging() -> None:
    """Configure application logging with request IDs."""

    logging.basicConfig(
        level=logging.INFO,
        format=("%(asctime)s %(levelname)s " "%(request_id)s %(name)s: %(message)s"),
        force=True,
    )

    request_filter = RequestIDFilter()

    for handler in logging.getLogger().handlers:
        handler.addFilter(request_filter)
