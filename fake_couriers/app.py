""" Module: app
    Description: Fake courier server for simulating courier partner APIs.
"""

import asyncio
import os
import random

from fastapi import FastAPI, HTTPException, Query


app = FastAPI(
    title="Fake Courier Server",
    description="Simulates SwiftKart, BluePost and DashLine APIs.",
    version="1.0.0"
)


COURIER_DELAY_SECONDS = float(
    os.getenv("COURIER_DELAY_SECONDS", "0.6")
)

COURIER_FAILURE_RATE = float(
    os.getenv("COURIER_FAILURE_RATE", "0.0")
)


COURIER_STATUSES = {
    "swiftkart": "IN_TRANSIT",
    "bluepost": "IN_TRANSIT",
    "dashline": "OUT_FOR_DELIVERY"
}


@app.get("/health")
async def health_check():
    return {"status": "ok"}


async def get_tracking(courier: str, order_id: str) -> dict:
    """ Simulate a courier tracking response """

    await asyncio.sleep(COURIER_DELAY_SECONDS)

    if random.random() < COURIER_FAILURE_RATE:
        raise HTTPException(
            status_code=503,
            detail=f"{courier} is temporarily unavailable"
        )

    return {
        "order_id": order_id,
        "status": COURIER_STATUSES[courier],
        "last_update": "2026-11-22T09:30:00Z"
    }


@app.get("/swiftkart/tracking")
async def swiftkart_tracking(
    order_id: str = Query(...)
):
    return await get_tracking("swiftkart", order_id)


@app.get("/bluepost/tracking")
async def bluepost_tracking(
    order_id: str = Query(...)
):
    return await get_tracking("bluepost", order_id)


@app.get("/dashline/tracking")
async def dashline_tracking(
    order_id: str = Query(...)
):
    return await get_tracking("dashline", order_id)
