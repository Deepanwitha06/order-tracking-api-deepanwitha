
"""
Module: benchmark
Description: Measures health endpoint latency during concurrent tracking requests.
"""

import asyncio
import statistics
import time

import httpx


BASE_URL = "http://127.0.0.1:8002"
REQUEST_COUNT = 20


async def measure_health(
    client: httpx.AsyncClient,
    tracking_tasks: list
) -> list:
    """
    Measure health endpoint response times while tracking requests run.
    """

    latencies = []

    while not all(task.done() for task in tracking_tasks):
        start = time.perf_counter()

        try:
            response = await client.get(
                f"{BASE_URL}/health",
                timeout=10
            )

            response.raise_for_status()

            latency = (time.perf_counter() - start) * 1000
            latencies.append(latency)

        except httpx.HTTPError:
            pass

        await asyncio.sleep(0.05)

    return latencies


async def benchmark_mode(mode: str):
    """
    Benchmark one tracking approach.
    """

    async with (
        httpx.AsyncClient(timeout=60) as tracking_client,
        httpx.AsyncClient(timeout=10) as health_client
    ):
        print(f"\nTesting mode: {mode}")

        tracking_tasks = [
            asyncio.create_task(
                tracking_client.get(
                    f"{BASE_URL}/demo/{mode}",
                    params={"order_id": f"ORD-{index + 1}"}
                )
            )
            for index in range(REQUEST_COUNT)
        ]

        start = time.perf_counter()

        health_latencies = await measure_health(
            health_client,
            tracking_tasks
        )

        responses = await asyncio.gather(
            *tracking_tasks,
            return_exceptions=True
        )

        total_time = time.perf_counter() - start

        successful = sum(
            1 for response in responses
            if isinstance(response, httpx.Response)
            and response.status_code == 200
        )

        if len(health_latencies) >= 2:
            p95 = statistics.quantiles(
                health_latencies,
                n=100
            )[94]

            print(f"Health p95: {p95:.2f} ms")
        else:
            print("Health p95: Insufficient samples")

        print(
            f"Successful tracking requests: "
            f"{successful}/{REQUEST_COUNT}"
        )

        print(f"Total time: {total_time:.2f} seconds")


async def main():
    """
    Run all three benchmark approaches.
    """

    for mode in ["sync", "thread", "async"]:
        await benchmark_mode(mode)


if __name__ == "__main__":
    asyncio.run(main())
