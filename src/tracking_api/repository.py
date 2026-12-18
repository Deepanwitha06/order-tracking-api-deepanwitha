
"""
Module: repository
Description: In-memory repository for order and courier webhook data.
"""

from typing import Any

from tracking_api.errors import OrderNotFound, InvalidOrderState


class OrderRepository:

    def __init__(self):
        self.orders: dict[str, dict[str, Any]] = {}
        self.order_counter = 1000

        # Maps courier AWB numbers to order IDs.
        self.awb_to_order: dict[str, str] = {}

        # Stores webhook event IDs to prevent duplicate processing.
        self.processed_events: set[str] = set()

    def create(self, order_data: dict[str, Any]) -> dict[str, Any]:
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
        order = self.orders.get(order_id)

        if order is None:
            raise OrderNotFound(f"Order {order_id} not found")

        return order

    def list(self) -> list[dict[str, Any]]:
        return list(self.orders.values())

    def cancel(self, order_id: str) -> None:
        order = self.orders.get(order_id)

        if order is None:
            raise OrderNotFound(f"Order {order_id} not found")

        if order["shipment_in_transit"]:
            raise InvalidOrderState(
                "Cannot cancel an order after shipment is in transit"
            )

        order["status"] = "CANCELLED"

    def register_awb(self, order_id: str, awb: str) -> None:
        """Associate a courier AWB number with an order."""

        self.get(order_id)
        self.awb_to_order[awb] = order_id

    def register_webhook_event(self, event_id: str) -> bool:
        """Register an event once; return False if it was already processed."""

        if event_id in self.processed_events:
            return False

        self.processed_events.add(event_id)
        return True

    def update_shipment_status(self, awb: str, status: str) -> None:
        """Update the order status using its courier AWB number."""

        order_id = self.awb_to_order.get(awb)

        if order_id is None:
            raise OrderNotFound(f"No order found for AWB {awb}")

        order = self.get(order_id)
        order["status"] = status

        if status in {"IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"}:
            order["shipment_in_transit"] = True
