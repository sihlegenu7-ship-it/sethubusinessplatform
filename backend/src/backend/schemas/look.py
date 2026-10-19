from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from .service import ServiceRead


class LookBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    description: str = Field(..., min_length=8, max_length=1000)
    image_url: str = Field(..., min_length=1, max_length=500)
    service_id: int | None = None
    starting_price: Decimal | None = Field(default=None, gt=0)


class LookCreate(LookBase):
    pass


class LookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, min_length=8, max_length=1000)
    image_url: str | None = Field(default=None, min_length=1, max_length=500)
    service_id: int | None = None
    starting_price: Decimal | None = Field(default=None, gt=0)


class LookRead(LookBase):
    id: int
    created_at: datetime
    updated_at: datetime
    service: ServiceRead | None = None

    model_config = ConfigDict(from_attributes=True)
