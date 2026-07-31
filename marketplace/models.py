"""Pydantic model for a Wildberries catalog product."""
from pydantic import BaseModel


class Product(BaseModel):
    id: int
    name: str = ""
    brand: str | None = None
    price: float | None = None      # rubles, after discount
    rating: float | None = None
    feedbacks: int = 0
    supplier: str | None = None
