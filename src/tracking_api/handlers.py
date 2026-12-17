
"""
Module: handlers
Description: Centralized exception handlers for the API.
"""

import logging
import uuid

from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from tracking_api.errors import OrderNotFound, InvalidOrderState


logger = logging.getLogger(__name__)


def get_request_id(request: Request) -> str:
    """
    Retrieve the request ID assigned to the current request.
    """

    return getattr(request.state, "request_id", "unknown")


async def order_not_found_handler(
    request: Request,
    exc: OrderNotFound
) -> JSONResponse:
    """
    Handle missing order errors.
    """

    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "ORDER_NOT_FOUND",
                "message": str(exc),
                "request_id": get_request_id(request)
            }
        }
    )


async def invalid_order_state_handler(
    request: Request,
    exc: InvalidOrderState
) -> JSONResponse:
    """
    Handle invalid order state errors.
    """

    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "INVALID_ORDER_STATE",
                "message": str(exc),
                "request_id": get_request_id(request)
            }
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle request validation errors.
    """

    details = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "issue": error["msg"]
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": details,
                "request_id": get_request_id(request)
            }
        }
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Handle unexpected server errors without exposing internal details.
    """

    request_id = get_request_id(request)

    logger.exception(
        "Unexpected error occurred. Request ID: %s",
        request_id
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL",
                "message": "Internal server error",
                "request_id": request_id
            }
        }
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
) -> JSONResponse:
    """
    Handle HTTP exceptions using the standard error response format.
    """

    error_codes = {
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED"
    }

    code = error_codes.get(exc.status_code, "HTTP_ERROR")

    message = (
        str(exc.detail)
        if isinstance(exc.detail, str)
        else "Request failed"
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": get_request_id(request)
            }
        }
    )