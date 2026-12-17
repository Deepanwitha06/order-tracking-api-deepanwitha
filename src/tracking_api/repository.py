"""   Module: repository
      Description: In-memory storage and management of orders. """

from typing import Any

class OrderRepository:
    """ Manages order storage and retrieval"""

    def __init__(self):
        self.orders:dict[str,dict[str,Any]]={}
        self.order_counter=1000

    def create(self,order_data: dict[str,Any]) -> dict[str,Any]:
        """ Store a new order and generate its order ID"""

        self.order_counter+=1
        order_id=f"ORD-{self.order_counter}"

        order={
            "order_id":order_id,
            "status":"CREATED",
            "shipment_in_transit":False,
            **order_data
        }

        self.orders[order_id]=order
        return order

    def get(self,order_id:str)-> dict[str,Any] | None:
        """ Retrive an order using its ID"""

        return self.orders.get(order_id)

    def list(self)->list[dict[str,Any]]:
        """ Retrive all sorted orders"""

        return list(self.orders.values())

    def cancel(self, order_id: str) -> bool:
        """Cancel an existing order."""

        order = self.orders.get(order_id)

        if order is None:
            return False
        if order["shipment_in_transit"]:
            return False
        order["status"] = "CANCELLED"
        return True