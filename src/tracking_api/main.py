"""
Module: main
Description: Entry point for the Unified Order Tracking API.
"""

from fastapi import FastAPI, Response, status, HTTPException, Query, Depends
from tracking_api.models import OrderCreate,OrderResponse
from tracking_api.repository import OrderRepository
from tracking_api.deps import get_repository, verify_api_key

app = FastAPI(
    title="Unified Order Tracking API",
    description="A centralized API for tracking orders across multiple couriers.",
    version="0.1.0"
)



@app.get("/health")
def health_check() -> dict[str, str]:
    """
    Check whether the API service is running.
    """
    return {
        "status": "ok",
        "version": "0.1.0"
    }


@app.post(
    "/v1/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED)
def create_order(
    order:OrderCreate,
    response:Response,repository: OrderRepository = Depends(get_repository),
    api_key: str = Depends(verify_api_key)
)->OrderResponse:
    """Create and store a new order """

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
    """ Retrieve an order using its order ID. """

    order = repository.get(order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    return order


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
    """ Retrieve orders with optional status filtering and pagination. """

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
    """Cancel an existing order."""

    order = repository.get(order_id)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    if order["shipment_in_transit"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot cancel an order while shipment is in transit"
        )

    repository.cancel(order_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
