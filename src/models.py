
from dataclasses import dataclass


@dataclass
class Customer:
    name: str
    phone: str
    email: str = None


@dataclass
class Restaurant:
    name: str
    location: str


@dataclass
class DeliveryPartner:
    name: str
    phone: str


@dataclass
class OrderItem:
    item_name: str
    quantity: int
    unit_price: float


@dataclass
class Order:
    customer_id: int
    restaurant_id: int
    order_date: str
    items: list
    partner_id: int = None
