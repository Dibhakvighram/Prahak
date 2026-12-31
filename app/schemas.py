from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class MenuItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    description: str
    price_paise: int
    price_inr: float = 0.0
    dietary_tag: str
    image_url: str
    is_signature: bool
    is_available: bool

    @model_validator(mode="after")
    def compute_inr(self):
        self.price_inr = round(self.price_paise / 100.0, 2)
        return self


class ReservationCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=120)
    contact: str = Field(..., min_length=5, max_length=160)
    reservation_date: date
    reservation_time: str = Field(..., min_length=3, max_length=20)
    party_size: int = Field(..., ge=1, le=12)
    special_requests: Optional[str] = Field(default=None, max_length=500)

    @field_validator("reservation_date")
    @classmethod
    def validate_future_date(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("Reservation date cannot be in the past.")
        return value


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    confirmation_code: str = ""
    customer_name: str
    contact: str
    reservation_date: date
    reservation_time: str
    party_size: int
    special_requests: Optional[str]
    status: str
    created_at: datetime

    @model_validator(mode="after")
    def set_code(self):
        self.confirmation_code = f"PRK-RES-{self.id:05d}"
        return self


class OrderItemInput(BaseModel):
    menu_item_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=1, le=25)


class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=7, max_length=30)
    email: str = Field(..., min_length=5, max_length=160)
    order_type: Literal["dine_in", "pickup", "delivery"]
    delivery_address: Optional[str] = Field(default=None, max_length=500)
    items: list[OrderItemInput] = Field(..., min_length=1)

    @model_validator(mode="after")
    def validate_address_for_delivery(self):
        if self.order_type == "delivery":
            if not self.delivery_address or len(self.delivery_address.strip()) < 8:
                raise ValueError("Please provide a complete delivery address for direct delivery.")
        return self


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    menu_item_id: int
    name_snapshot: str
    unit_price_paise: int
    quantity: int


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_number: str
    customer_name: str
    phone: str
    email: str
    order_type: str
    delivery_address: Optional[str]
    subtotal_paise: int
    tax_paise: int
    delivery_fee_paise: int
    total_paise: int
    status: str
    created_at: datetime
    items: list[OrderItemOut] = []


class PaymentCreateOrderRequest(BaseModel):
    order_id: int = Field(..., gt=0)


class PaymentCreateOrderResponse(BaseModel):
    order_id: int
    order_number: str
    gateway_order_id: str
    amount_paise: int
    currency: str = "INR"
    key_id: str
    mock_mode: bool
    customer_name: str
    customer_email: str
    customer_phone: str


class PaymentVerifyRequest(BaseModel):
    order_id: int = Field(..., gt=0)
    razorpay_order_id: str = Field(..., min_length=3)
    razorpay_payment_id: str = Field(..., min_length=3)
    razorpay_signature: str = Field(..., min_length=3)
