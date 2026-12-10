from datetime import date as Date
from decimal import Decimal

from pydantic import BaseModel


class Item(BaseModel):
    name: str
    quantity: int
    price: Decimal


class Invoice(BaseModel):
    vendor: str
    date: Date | None = None
    total: Decimal
    items: list[Item]


class Product(BaseModel):
    name: str
    price: Decimal
    in_stock: bool
