import random
import string

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user_optional
from app.config import settings
from app.database import get_db
from app.models import MenuItem, Order, OrderItem
from app.schemas import OrderCreate, OrderOut

router = APIRouter(prefix="/api/orders", tags=["Orders"])


def _generate_order_number() -> str:
    suffix = "".join(random.choices(string.digits, k=6))
    return f"PRK-{suffix}"


def compute_order_totals(subtotal_paise: int, order_type: str) -> tuple[int, int, int]:
    """Return (tax_paise, delivery_fee_paise, total_paise) strictly on the server."""
    tax_paise = round(subtotal_paise * (settings.gst_rate_percent / 100.0))
    if order_type == "delivery":
        delivery_fee_paise = (
            0
            if subtotal_paise >= settings.free_delivery_threshold_paise
            else settings.delivery_fee_paise
        )
    else:
        delivery_fee_paise = 0
    total_paise = subtotal_paise + tax_paise + delivery_fee_paise
    return tax_paise, delivery_fee_paise, total_paise


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, request: Request, db: Session = Depends(get_db)):
    current_user = get_current_user_optional(request, db)
    # Strictly ignore any client-supplied prices; look up DB values only
    requested_ids = {item.menu_item_id for item in payload.items}
    db_items = (
        db.query(MenuItem)
        .filter(MenuItem.id.in_(requested_ids), MenuItem.is_available.is_(True))
        .all()
    )
    items_by_id = {m.id: m for m in db_items}

    if len(items_by_id) != len(requested_ids):
        missing = sorted(requested_ids - set(items_by_id.keys()))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"One or more menu items are unavailable or invalid: {missing}",
        )

    # Aggregate quantities in case duplicate IDs were submitted
    qty_by_id: dict[int, int] = {}
    for entry in payload.items:
        qty_by_id[entry.menu_item_id] = qty_by_id.get(entry.menu_item_id, 0) + entry.quantity

    subtotal_paise = 0
    order_items_models: list[OrderItem] = []
    for item_id, qty in qty_by_id.items():
        menu_item = items_by_id[item_id]
        subtotal_paise += menu_item.price_paise * qty
        order_items_models.append(
            OrderItem(
                menu_item_id=menu_item.id,
                name_snapshot=menu_item.name,
                unit_price_paise=menu_item.price_paise,
                quantity=qty,
            )
        )

    tax_paise, delivery_fee_paise, total_paise = compute_order_totals(
        subtotal_paise, payload.order_type
    )

    order_number = _generate_order_number()
    while db.query(Order).filter(Order.order_number == order_number).first() is not None:
        order_number = _generate_order_number()

    order = Order(
        user_id=current_user.id if current_user else None,
        order_number=order_number,
        customer_name=payload.customer_name.strip(),
        phone=payload.phone.strip(),
        email=payload.email.strip(),
        order_type=payload.order_type,
        delivery_address=payload.delivery_address.strip() if payload.order_type == "delivery" and payload.delivery_address else None,
        subtotal_paise=subtotal_paise,
        tax_paise=tax_paise,
        delivery_fee_paise=delivery_fee_paise,
        total_paise=total_paise,
        status="pending",
        items=order_items_models,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found.")
    return order
