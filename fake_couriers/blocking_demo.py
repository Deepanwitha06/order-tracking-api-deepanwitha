
"""
Module: blocking_demo
Description: Demonstrates blocking and non-blocking HTTP calls.
"""

import asyncio

import httpx
import requests

from fastapi import FastAPI, Query


app = FastAPI(
    title="Blocking vs Non-Blocking Demo",
    description="Compares synchronous, threaded and asynchronous HTTP calls.",
    version="1.0.0"
)


COURIER_URLS = [
    "http://127.0.0.1:8001/swiftkart/tracking",
    "http://127.0.0.1:8001/bluepost/tracking",
    "http://127.0.0.1:8001/dashline/tracking"
]


@app.get("/health")
async def health_check():
    return {"status": "ok"}


def fetch_with_requests(order_id: str) -> list:
    results = []

    for url in COURIER_URLS:
        response = requests.get(
            url,
            params={"order_id": order_id},
            timeout=5
        )
        response.raise_for_status()
        results.append(response.json())

    return results


@app.get("/demo/sync")
async def sync_demo(order_id: str = Query("ORD-1001")):
    results = fetch_with_requests(order_id)
    return {"method": "synchronous requests", "results": results}


@app.get("/demo/thread")
async def thread_demo(order_id: str = Query("ORD-1001")):
    results = await asyncio.to_thread(
        fetch_with_requests,
        order_id
    )
    return {"method": "asyncio.to_thread", "results": results}


@app.get("/demo/async")
async def async_demo(order_id: str = Query("ORD-1001")):
    async with httpx.AsyncClient(timeout=5) as client:
        tasks = [
            client.get(url, params={"order_id": order_id})
            for url in COURIER_URLS
        ]

        responses = await asyncio.gather(*tasks)

        for response in responses:
            response.raise_for_status()

        results = [response.json() for response in responses]

    return {"method": "httpx.AsyncClient", "results": results}
