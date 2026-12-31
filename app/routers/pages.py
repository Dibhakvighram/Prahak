from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user_optional
from app.config import settings
from app.database import get_db
from app.models import MenuItem, Order, Payment

router = APIRouter(tags=["Pages"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if user:
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse(request=request, name="login.html", context={})


@router.get("/", response_class=HTMLResponse)
def order_menu_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    items = (
        db.query(MenuItem)
        .filter(MenuItem.is_available.is_(True))
        .order_by(MenuItem.category.asc(), MenuItem.name.asc())
        .all()
    )
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "user": user,
            "menu_items": items,
            "mock_mode": settings.payment_mock_mode,
        },
    )


@router.get("/menu")
def menu_redirect():
    return RedirectResponse(url="/", status_code=302)


@router.get("/orders", response_class=HTMLResponse)
def my_orders_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    orders = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return templates.TemplateResponse(
        request=request,
        name="orders.html",
        context={"user": user, "orders": orders},
    )


@router.get("/checkout", response_class=HTMLResponse)
def checkout_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse(
        request=request,
        name="checkout.html",
        context={
            "user": user,
            "gst_rate_percent": settings.gst_rate_percent,
            "delivery_fee_paise": settings.delivery_fee_paise,
            "free_delivery_threshold_paise": settings.free_delivery_threshold_paise,
            "mock_mode": settings.payment_mock_mode,
            "razorpay_key_id": settings.razorpay_key_id,
        },
    )




@router.get("/payment", response_class=HTMLResponse)
def payment_page(
    request: Request,
    order_id: int = Query(..., gt=0),
    db: Session = Depends(get_db),
):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return templates.TemplateResponse(
        request=request,
        name="payment.html",
        context={"user": user, "order": order},
    )


@router.get("/payment/success", response_class=HTMLResponse)
def payment_success_page(
    request: Request,
    order_id: int = Query(..., gt=0),
    db: Session = Depends(get_db),
):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    latest_payment = (
        db.query(Payment)
        .filter(Payment.order_id == order.id)
        .order_by(Payment.id.desc())
        .first()
    )
    return templates.TemplateResponse(
        request=request,
        name="success.html",
        context={"user": user, "order": order, "payment": latest_payment},
    )


@router.get("/payment/failed", response_class=HTMLResponse)
def payment_failed_page(
    request: Request,
    order_id: int = Query(..., gt=0),
    reason: str = Query(default="Payment could not be completed or verified."),
    db: Session = Depends(get_db),
):
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return templates.TemplateResponse(
        request=request,
        name="failed.html",
        context={"user": user, "order": order, "reason": reason},
    )
