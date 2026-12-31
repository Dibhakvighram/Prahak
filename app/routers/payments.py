import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order, Payment

router = APIRouter(prefix="/api/payments", tags=["Payments"])


class DirectPaymentRequest(BaseModel):
    order_id: int = Field(..., gt=0)
    method: str = Field(..., min_length=2, max_length=30)  # upi | card | cod


@router.post("/complete")
def complete_direct_payment(payload: DirectPaymentRequest, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == payload.order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")

    if order.status == "paid":
        existing = (
            db.query(Payment)
            .filter(Payment.order_id == order.id)
            .order_by(Payment.id.desc())
            .first()
        )
        return {
            "status": "paid",
            "order_id": order.id,
            "order_number": order.order_number,
            "payment_id": existing.gateway_payment_id if existing else f"PAY-{order.id}",
        }

    method_tag = payload.method.strip().upper()[:6]
    payment_id = f"PAY-{method_tag}-{secrets.token_hex(4).upper()}"
    order_ref = f"DIRECT-{secrets.token_hex(4).upper()}"

    payment = Payment(
        order_id=order.id,
        gateway_order_id=order_ref,
        gateway_payment_id=payment_id,
        amount_paise=order.total_paise,
        currency="INR",
        status="captured",
    )
    order.status = "paid"
    db.add(payment)
    db.commit()

    return {
        "status": "paid",
        "order_id": order.id,
        "order_number": order.order_number,
        "payment_id": payment_id,
    }
