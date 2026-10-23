
from __future__ import annotations

from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .customer import CustomerContactInput, CustomerRead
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


class LookSummary(BaseModel):
    id: int
    title: str
    image_url: str

    model_config = ConfigDict(from_attributes=True)


class AppointmentRead(AppointmentBase):
    id: int
    reference: str | None = None
    look_id: int | None = None
    created_at: datetime
    updated_at: datetime
    customer: CustomerRead | None = None
    service: ServiceRead | None = None
    look: LookSummary | None = None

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


class BookingCreate(CustomerContactInput):
    """Public booking request: customer details and appointment in one submission."""

    service_id: int = Field(..., gt=0)
    look_id: int | None = Field(default=None, gt=0)
    appointment_date: date
    start_time: time
    notes: str | None = Field(default=None, max_length=1000)


class BookingConfirmation(BaseModel):
    """Customer-facing booking confirmation - no other customers' data or admin fields."""

    reference: str
    service_name: str
    look_title: str | None = None
    appointment_date: date
    start_time: time
    status: AppointmentStatus
