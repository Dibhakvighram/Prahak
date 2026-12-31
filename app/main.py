from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import MenuItem
from app.routers import auth, menu, orders, pages, payments, reservations
from app.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(MenuItem).count() == 0:
            seed_database()
    finally:
        db.close()
    yield


app = FastAPI(
    title=f"{settings.app_name} Direct Ordering Platform",
    version="1.1.0",
    description="Login-first direct food ordering API for Prahak (Godavari Specials & Hak Specials).",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(reservations.router)
app.include_router(orders.router)
app.include_router(payments.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "mock_payment_mode": settings.payment_mock_mode,
    }
