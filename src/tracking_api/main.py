"""
Module: main
Description: Entry point for the Unified Order Tracking API.
"""

from fastapi import FastAPI, Response, status,  HTTPException, Query
from tracking_api.models import OrderCreate,OrderResponse
from tracking_api.repository import OrderRepository

app = FastAPI(
    title="Unified Order Tracking API",
    description="A centralized API for tracking orders across multiple couriers.",
    version="0.1.0"
)

order_repository=OrderRepository()


@app.get("/health")
def health_check() -> dict[str, str]:
    """
    Check whether the API service is running.
    """
    return {
        "status": "ok",
        "version": "0.1.0"
    }

""" M2
@app.post("/v1/orders")
def validate_ordeer(order:OrderCreate)->dict[str,str|int]:
    Accept an order only after successful pydantic validation

    return{
        "message": "Order payload is valid",
        "customer_name":order.customer_name,
        "item_count":len(order.items),
        "total":str(order.total)
    }"""


@app.post(
    "/v1/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED)
def create_order(
    order:OrderCreate,
    response:Response
)->OrderResponse:
    """Create and store a new order """

    order_data = order.model_dump()
    order_data["total"] = order.total

    created_order = order_repository.create(order_data)

    response.headers["Location"] = (
        f"/v1/orders/{created_order['order_id']}"
    )

    return created_order




@app.get(
    "/v1/orders/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK
)
def get_order(order_id: str) -> OrderResponse:
    """ Retrieve an order using its order ID. """

    order = order_repository.get(order_id)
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
    offset: int = Query(default=0, ge=0)
) -> list[OrderResponse]:
    """ Retrieve orders with optional status filtering and pagination. """

    orders = order_repository.list()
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
def cancel_order(order_id: str) -> Response:
    """Cancel an existing order."""

    order = order_repository.get(order_id)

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

    order_repository.cancel(order_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
