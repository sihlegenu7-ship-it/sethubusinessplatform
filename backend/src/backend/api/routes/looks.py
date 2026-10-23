from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.auth import require_admin
from backend.database import get_db
from backend.models.core import Look, Service
from backend.schemas.look import LookCreate, LookRead, LookUpdate

router = APIRouter(prefix="/api", tags=["looks"])


@router.get("/looks", response_model=list[LookRead])
def list_looks(db: Session = Depends(get_db)) -> list[Look]:
    return db.query(Look).order_by(Look.created_at.desc()).all()


@router.get("/looks/{look_id}", response_model=LookRead)
def get_look(look_id: int, db: Session = Depends(get_db)) -> Look:
    look = db.get(Look, look_id)
    if look is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Look not found.")
    return look


@router.post(
    "/looks",
    response_model=LookRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_look(payload: LookCreate, db: Session = Depends(get_db)) -> Look:
    if payload.service_id is not None:
        service = db.get(Service, payload.service_id)
        if service is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")

    look = Look(**payload.model_dump())
    db.add(look)
    db.commit()
    db.refresh(look)
    return look


@router.put("/looks/{look_id}", response_model=LookRead, dependencies=[Depends(require_admin)])
def update_look(look_id: int, payload: LookUpdate, db: Session = Depends(get_db)) -> Look:
    look = db.get(Look, look_id)
    if look is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Look not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "service_id" in update_data and update_data["service_id"] is not None:
        service = db.get(Service, update_data["service_id"])
        if service is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found.")

    for key, value in update_data.items():
        setattr(look, key, value)

    db.commit()
    db.refresh(look)
    return look
