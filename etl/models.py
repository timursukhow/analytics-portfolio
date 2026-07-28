"""Pydantic models for validating raw ingested records before they hit the DB."""
from datetime import date

from pydantic import BaseModel, Field, field_validator


class RevenueEvent(BaseModel):
    """One per-player, per-day revenue record."""

    player_id: int = Field(gt=0)
    date: date
    ad_revenue: float = Field(ge=0)
    iap_revenue: float = Field(ge=0)

    @field_validator("ad_revenue", "iap_revenue")
    @classmethod
    def finite(cls, v: float) -> float:
        if v != v:  # NaN
            raise ValueError("revenue must be a finite number")
        return v
