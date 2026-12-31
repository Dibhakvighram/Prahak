import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = "Prahak"
    app_env: str = os.getenv("APP_ENV", "development")
    secret_key: str = os.getenv("SECRET_KEY", "dev-insecure-change-in-production")
    admin_api_key: str = os.getenv("ADMIN_API_KEY", "dev-admin-key")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./prahak.db")

    gst_rate_percent: float = float(os.getenv("GST_RATE_PERCENT", "5"))
    delivery_fee_paise: int = int(os.getenv("DELIVERY_FEE_PAISE", "4900"))
    free_delivery_threshold_paise: int = int(os.getenv("FREE_DELIVERY_THRESHOLD_PAISE", "99900"))

    payment_mock_mode: bool = _as_bool(os.getenv("PAYMENT_MOCK_MODE", "true"), default=True)
    razorpay_key_id: str = os.getenv("RAZORPAY_KEY_ID", "")
    razorpay_key_secret: str = os.getenv("RAZORPAY_KEY_SECRET", "")
    razorpay_webhook_secret: str = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")


settings = Settings()
