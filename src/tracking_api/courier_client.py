""" Module: courier_client
    Description: Asynchronous client for fetching courier tracking details.
"""

import asyncio

import httpx


COURIER_URLS = {
    "swiftkart": "http://127.0.0.1:8001/swiftkart/tracking",
    "bluepost": "http://127.0.0.1:8001/bluepost/tracking",
    "dashline": "http://127.0.0.1:8001/dashline/tracking"
}


async def fetch_courier_tracking(
    client: httpx.AsyncClient,
    courier: str,
    url: str,
    order_id: str,
    semaphore: asyncio.Semaphore
) -> dict:
    """ Fetch tracking information from one courier """

    async with semaphore:
        response = await client.get(
            url,
            params={"order_id": order_id}
        )

        response.raise_for_status()

        return {
            "courier": courier,
            **response.json()
        }


async def fetch_all_couriers(
    client: httpx.AsyncClient,
    order_id: str,
    courier_urls: dict[str, str]
) -> dict:
    """
    Fetch tracking information from all couriers concurrently.
    """

    semaphore = asyncio.Semaphore(3)

    tasks = [
        fetch_courier_tracking(
            client,
            courier,
            url,
            order_id,
            semaphore
        )
        for courier, url in courier_urls.items()
    ]

    responses = await asyncio.gather(
        *tasks,
        return_exceptions=True
    )

    results = []
    errors = []

    for courier, response in zip(courier_urls, responses):
        if isinstance(response, Exception):
            if isinstance(response, httpx.TimeoutException):
                reason = "timeout after 2.0s"
            else:
                reason = str(response)

            errors.append({
                "courier": courier,
                "reason": reason
            })
        else:
            results.append(response)

    return {
        "order_id": order_id,
        "results": results,
        "errors": errors,
        "partial": len(errors) > 0
    }
