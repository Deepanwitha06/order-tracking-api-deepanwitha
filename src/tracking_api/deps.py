""" Module: deps
    Description: FastAPI dependencies for repository access and API key security.
"""

from fastapi import Header, HTTPException, Depends, status

from tracking_api.config import settings
from tracking_api.repository import OrderRepository


order_repository = OrderRepository()

def get_repository() -> OrderRepository:
    """ Provide the shared order repository """
    return order_repository


def verify_api_key(
    x_api_key: str | None = Header(default=None)
) -> str:
    """ Verify whether the provided API key is valid """

    if not x_api_key or x_api_key not in settings.API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )

    return x_api_key