""" Module: repository
    Description: In-memory storage and management of orders.
"""

from typing import Any

from tracking_api.errors import OrderNotFound, InvalidOrderState


class OrderRepository:
    """ Manages order storage and retrieval """

    def __init__(self):
        self.orders: dict[str, dict[str, Any]] = {}
        self.order_counter = 1000

    def create(self, order_data: dict[str, Any]) -> dict[str, Any]:
        """ Store a new order and generate its order ID """

        self.order_counter += 1
        order_id = f"ORD-{self.order_counter}"

        order = {
            "order_id": order_id,
            "status": "CREATED",
            "shipment_in_transit": False,
            **order_data
        }

        self.orders[order_id] = order
        return order

    def get(self, order_id: str) -> dict[str, Any]:
        """ Retrieve an order using its ID."""

        order = self.orders.get(order_id)

        if order is None:
            raise OrderNotFound(f"Order {order_id} not found")

        return order

    def list(self) -> list[dict[str, Any]]:
        """ Retrieve all stored orders """

        return list(self.orders.values())

    def cancel(self, order_id: str) -> None:
        """ Cancel an existing order if shipment is not in transit  """

        order = self.orders.get(order_id)

        if order is None:
            raise OrderNotFound(f"Order {order_id} not found")

        if order["shipment_in_transit"]:
            raise InvalidOrderState(
                f"Order {order_id} cannot be cancelled because shipment is in transit"
            )

        order["status"] = "CANCELLED"
