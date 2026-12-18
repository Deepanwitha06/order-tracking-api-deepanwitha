"""
Module: request_context
Description: Stores request IDs using context variables.
"""

from contextvars import ContextVar

request_id_context: ContextVar[str] = ContextVar("request_id", default="system")
