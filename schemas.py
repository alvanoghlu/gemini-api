from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class Item(BaseModel):
    name: str
    quantity: int
    price: Decimal


class Invoice(BaseModel):
    vendor: str
    date: date
    total: Decimal
    items: list[Item]
