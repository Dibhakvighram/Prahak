import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Reservation
from app.schemas import ReservationCreate, ReservationOut

router = APIRouter(prefix="/api/reservations", tags=["Reservations"])


@router.post("", response_model=ReservationOut, status_code=status.HTTP_201_CREATED)
def create_reservation(payload: ReservationCreate, db: Session = Depends(get_db)):
    reservation = Reservation(
        customer_name=payload.customer_name.strip(),
        contact=payload.contact.strip(),
        reservation_date=payload.reservation_date,
        reservation_time=payload.reservation_time.strip(),
        party_size=payload.party_size,
        special_requests=payload.special_requests.strip() if payload.special_requests else None,
        status="confirmed",
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


@router.get("", response_model=list[ReservationOut])
def list_reservations(
    x_admin_key: str = Header(..., alias="X-Admin-Key"),
    db: Session = Depends(get_db),
):
    if not hmac.compare_digest(x_admin_key, settings.admin_api_key):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin credentials.",
        )
    return db.query(Reservation).order_by(Reservation.created_at.desc()).all()
