from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.core import Appointment, Customer, Service
from backend.schemas.appointment import AppointmentCreate, AppointmentRead, AppointmentUpdate, AppointmentLookup
from backend.utils import generate_appointment_reference

router = APIRouter(prefix="/api", tags=["appointments"])


class AppointmentLookupRequest(BaseModel):
    """Customer request to lookup their appointment"""
    reference: str
    email: EmailStr | None = None
    phone: str | None = None


@router.get("/appointments", response_model=list[AppointmentRead])
def list_appointments(db: Session = Depends(get_db)) -> list[Appointment]:
    return db.query(Appointment).order_by(Appointment.appointment_date.asc(), Appointment.start_time.asc()).all()


@router.get("/appointments/{appointment_id}", response_model=AppointmentRead)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)) -> Appointment:
    appointment = db.get(Appointment, appointment_id)
    if appointment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found.")
    return appointment


@router.post("/appointments", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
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


@router.put("/appointments/{appointment_id}", response_model=AppointmentRead)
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
