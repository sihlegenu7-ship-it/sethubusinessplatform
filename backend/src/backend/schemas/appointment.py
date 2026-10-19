
from __future__ import annotations

from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .customer import CustomerRead
from .service import ServiceRead


AppointmentStatus = Literal["pending", "confirmed", "completed", "cancelled"]


class AppointmentBase(BaseModel):
    customer_id: int = Field(..., gt=0)
    service_id: int = Field(..., gt=0)
    appointment_date: date
    start_time: time
    notes: str | None = None
    status: AppointmentStatus = "pending"


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentUpdate(BaseModel):
    customer_id: int | None = Field(default=None, gt=0)
    service_id: int | None = Field(default=None, gt=0)
    appointment_date: date | None = None
    start_time: time | None = None
    notes: str | None = None
    status: AppointmentStatus | None = None


class AppointmentRead(AppointmentBase):
    id: int
    reference: str | None = None
    created_at: datetime
    updated_at: datetime
    customer: CustomerRead | None = None
    service: ServiceRead | None = None

    model_config = ConfigDict(from_attributes=True)


class AppointmentLookup(BaseModel):
    """Customer-facing appointment lookup response - minimal details for privacy"""
    reference: str
    service_name: str
    appointment_date: date
    start_time: time
    status: AppointmentStatus
    customer_first_name: str
    customer_last_name: str

    model_config = ConfigDict(from_attributes=True)
