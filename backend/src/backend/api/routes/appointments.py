from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from backend.auth import require_admin
from backend.database import get_db
from backend.models.core import Appointment, Customer, Look, Service
from backend.schemas.appointment import (
    AppointmentCreate,
    AppointmentLookup,
    AppointmentRead,
    AppointmentUpdate,
    BookingConfirmation,
    BookingCreate,
)
from backend.utils import generate_appointment_reference

router = APIRouter(prefix="/api", tags=["appointments"])


class AppointmentLookupRequest(BaseModel):
    """Customer request to lookup their appointment"""
    reference: str
    email: EmailStr | None = None
    phone: str | None = None


@router.get("/appointments", response_model=list[AppointmentRead], dependencies=[Depends(require_admin)])
def list_appointments(db: Session = Depends(get_db)) -> list[Appointment]:
    return db.query(Appointment).order_by(Appointment.appointment_date.asc(), Appointment.start_time.asc()).all()


@router.get("/appointments/{appointment_id}", response_model=AppointmentRead, dependencies=[Depends(require_admin)])
def get_appointment(appointment_id: int, db: Session = Depends(get_db)) -> Appointment:
    appointment = db.get(Appointment, appointment_id)
    if appointment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found.")
    return appointment


@router.post(
    "/appointments",
    response_model=AppointmentRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)) -> Appointment:
    customer = db.get(Customer, payload.customer_id)
    if customer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")

    service = db.get(Service, payload.service_id)
    if service is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")

    appointment = Appointment(**payload.model_dump())
    appointment.reference = generate_appointment_reference()
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@router.put("/appointments/{appointment_id}", response_model=AppointmentRead, dependencies=[Depends(require_admin)])
def update_appointment(appointment_id: int, payload: AppointmentUpdate, db: Session = Depends(get_db)) -> Appointment:
    appointment = db.get(Appointment, appointment_id)
    if appointment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found.")

    update_data = payload.model_dump(exclude_unset=True)

    if "customer_id" in update_data and update_data["customer_id"] is not None:
        customer = db.get(Customer, update_data["customer_id"])
        if customer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")

    if "service_id" in update_data and update_data["service_id"] is not None:
        service = db.get(Service, update_data["service_id"])
        if service is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")

    for key, value in update_data.items():
        setattr(appointment, key, value)

    db.commit()
    db.refresh(appointment)
    return appointment


@router.post("/bookings", response_model=BookingConfirmation, status_code=status.HTTP_201_CREATED)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)) -> dict:
    """
    Public endpoint for customers to request an appointment.
    Creates the customer and appointment together; new bookings always start as pending.
    """
    service = db.get(Service, payload.service_id)
    if service is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")

    look = None
    if payload.look_id is not None:
        look = db.get(Look, payload.look_id)
        if look is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Look not found.")
        if look.service_id is not None and look.service_id != service.id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="The selected look belongs to a different service.",
            )

    customer = Customer(
        first_name=payload.first_name,
        last_name=payload.last_name,
        phone=payload.phone,
        email=payload.email,
    )
    appointment = Appointment(
        customer=customer,
        service=service,
        look=look,
        appointment_date=payload.appointment_date,
        start_time=payload.start_time,
        notes=payload.notes,
        reference=generate_appointment_reference(),
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    return {
        "reference": appointment.reference,
        "service_name": service.name,
        "look_title": look.title if look else None,
        "appointment_date": appointment.appointment_date,
        "start_time": appointment.start_time,
        "status": appointment.status,
    }


@router.post("/appointments/lookup", response_model=AppointmentLookup)
def lookup_appointment(payload: AppointmentLookupRequest, db: Session = Depends(get_db)) -> dict:
    """
    Public endpoint for customers to lookup their appointment by reference.
    Requires email or phone for verification - privacy protection.
    """
    if not payload.email and not payload.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either email or phone is required for verification."
        )

    appointment = db.query(Appointment).filter(Appointment.reference == payload.reference).first()
    if appointment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found.")

    # Verify customer identity - must match email or phone
    customer = appointment.customer
    if payload.email and customer.email and payload.email.lower() == customer.email.lower():
        verified = True
    elif payload.phone and customer.phone and payload.phone == customer.phone:
        verified = True
    else:
        verified = False

    if not verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or phone for this appointment."
        )

    # Return limited details for customer (no admin info)
    return {
        "reference": appointment.reference,
        "service_name": appointment.service.name,
        "appointment_date": appointment.appointment_date,
        "start_time": appointment.start_time,
        "status": appointment.status,
        "customer_first_name": customer.first_name,
        "customer_last_name": customer.last_name,
    }
