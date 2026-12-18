"""
Module: models
Description: Pydantic models for order request validation.
"""

from decimal import Decimal
from typing import Literal
from datetime import datetime

from pydantic import BaseModel, Field, model_validator

class Address(BaseModel):
    """ Represents and validates the customers delivery address"""

    line1:str=Field(min_length=3,max_length=120)
    city:str=Field(min_length=2)
    pincode:str=Field(pattern=r"^[1-9][0-9]{5}$")


class OrderItem(BaseModel):
    """ Represents an individual product in an order"""

    sku:str
    qty:int=Field(gt=0,le=20)
    unit_price:Decimal=Field(gt=0,decimal_places=2)

class OrderCreate(BaseModel):
    """ Represents and validates a complete order request"""

    customer_name:str = Field(min_length=2,max_length=60)
    phone:str= Field(pattern=r"^[6-9][0-9]{9}$")
    address:Address
    items:list[OrderItem]=Field(min_length=1)
    payment_mode: Literal["PREPAID","COD"]
    cod_amount: Decimal | None=None
    @property
    def total(self)->Decimal:
        """ Calculate the total value of all order items"""
        
        return sum(
            (item.qty*item.unit_price for item in self.items),
            Decimal("0.00")
        )

    @model_validator(mode="after")
    def validate_payment(self):
        """ Validate COD and PREPAID payment requirements"""

        if self.payment_mode=="COD":
            if self.cod_amount is None:
                raise ValueError("COD amount is required for COD orders")

            if self.cod_amount != self.total:
                raise ValueError("COD amount must equal the order total")

        elif "cod_amount" in self.model_fields_set:
            raise ValueError("COD amount must be absent for PREPAID orders")

        return self

class OrderResponse(BaseModel):
    """ Defines the public response returned for an order"""

    order_id: str
    status: Literal["CREATED", "CANCELLED"]
    total: Decimal


class WebhookEvent(BaseModel):
    """Represents and validates an incoming courier webhook event."""

    event_id: str = Field(min_length=1)
    awb: str = Field(min_length=1)
    status: Literal[
        "IN_TRANSIT",
        "OUT_FOR_DELIVERY",
        "DELIVERED"
    ]
    occurred_at: datetime
