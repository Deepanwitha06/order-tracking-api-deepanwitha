"""
Module: main
Description: Entry point for the Unified Order Tracking API.
"""

from fastapi import FastAPI
from tracking_api.models import OrderCreate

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

@app.post("/v1/orders")
def validate_ordeer(order:OrderCreate)->dict[str,str|int]:
    """ Accept an order only after successful pydantic validation"""

    return{
        "message": "Order payload is valid",
        "customer_name":order.customer_name,
        "item_count":len(order.items),
        "total":str(order.total)
    }