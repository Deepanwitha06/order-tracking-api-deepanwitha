""" Module: main
    Description: Entry point for the Unified Order Tracking API.
"""
import uuid
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi import FastAPI, Response, status, Query, Depends, Request
from tracking_api.handlers import (
    order_not_found_handler,
    invalid_order_state_handler,
    validation_exception_handler,
    unexpected_exception_handler,
    http_exception_handler
)
from fastapi.exceptions import RequestValidationError
from tracking_api.models import OrderCreate, OrderResponse
from tracking_api.repository import OrderRepository
from tracking_api.deps import get_repository, verify_api_key
from tracking_api.errors import OrderNotFound, InvalidOrderState
from tracking_api.courier_client import fetch_all_couriers, COURIER_URLS



@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the shared asynchronous HTTP client.
    """

    app.state.http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(2.0)
    )

    yield

    await app.state.http_client.aclose()

app = FastAPI(
    title="Unified Order Tracking API",
    description="A centralized API for tracking orders across multiple couriers.",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """ Check whether the API service is running """

    return {
        "status": "ok",
        "version": "0.1.0"
    }


@app.post(
    "/v1/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order: OrderCreate,
    response: Response,
    repository: OrderRepository = Depends(get_repository),
    api_key: str = Depends(verify_api_key)
) -> OrderResponse:
    """ Create and store a new order """

    order_data = order.model_dump()
    order_data["total"] = order.total

    created_order = repository.create(order_data)

    response.headers["Location"] = (
        f"/v1/orders/{created_order['order_id']}"
    )

    return created_order


@app.get(
    "/v1/orders/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK
)
def get_order(
    order_id: str,
    repository: OrderRepository = Depends(get_repository),
    api_key: str = Depends(verify_api_key)
) -> OrderResponse:
    """ Retrieve an order using its order ID """

    return repository.get(order_id)


@app.get(
    "/v1/orders",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK
)
def get_orders(
    response: Response,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=10, gt=0, le=100),
    offset: int = Query(default=0, ge=0),
    repository: OrderRepository = Depends(get_repository),
    api_key: str = Depends(verify_api_key)
) -> list[OrderResponse]:
    """ Retrieve orders with optional status filtering and pagination """

    orders = repository.list()

    if status_filter is not None:
        orders = [
            order for order in orders
            if order["status"] == status_filter
        ]

    total_count = len(orders)

    response.headers["X-Total-Count"] = str(total_count)

    return orders[offset:offset + limit]


@app.delete(
    "/v1/orders/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def cancel_order(
    order_id: str,
    repository: OrderRepository = Depends(get_repository),
    api_key: str = Depends(verify_api_key)
) -> Response:
    """ Cancel an existing order """

    repository.cancel(order_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """
    Assign a unique request ID to every incoming request.
    """

    request_id = f"req-{uuid.uuid4().hex[:12]}"
    request.state.request_id = request_id

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    return response

app.add_exception_handler(
    OrderNotFound,
    order_not_found_handler
)

app.add_exception_handler(
    InvalidOrderState,
    invalid_order_state_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler
)

app.add_exception_handler(
    Exception,
    unexpected_exception_handler
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(OrderNotFound, order_not_found_handler)
app.add_exception_handler(InvalidOrderState, invalid_order_state_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, unexpected_exception_handler)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the shared HTTP client lifecycle.
    """

    app.state.http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(2.0)
    )

    yield

    await app.state.http_client.aclose()

@app.get("/v1/orders/{order_id}/tracking")
async def get_order_tracking(
    order_id: str,
    request: Request,
    response: Response,
    repository: OrderRepository = Depends(get_repository),
    api_key: str = Depends(verify_api_key)
) -> dict:
    """
    Fetch tracking information from all courier partners concurrently.
    """

    # Confirm that the order exists.
    repository.get(order_id)

    # Reuse the shared HTTP client created during application startup.
    client = request.app.state.http_client

    # Fetch tracking information from all couriers concurrently.
    tracking_data = await fetch_all_couriers(
        client,
        order_id,
        COURIER_URLS
    )

    # Indicate when one or more courier requests failed.
    if tracking_data["partial"]:
        response.headers["X-Partial-Result"] = "true"

    return tracking_data