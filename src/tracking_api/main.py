"""
Module: main
Description: Entry point for the Unified Order Tracking API.
"""

from fastapi import FastAPI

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