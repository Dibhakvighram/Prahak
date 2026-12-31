# Prahak — Full-Stack Restaurant Web Application

Production-ready FastAPI + SQLAlchemy + Jinja2 + Razorpay web application for **Prahak** (Indiranagar, Bengaluru), featuring:

- **Godavari Specials (6 items):** Prawns Biryani, Natukodi Pulav, Crab Biryani, Crab Fry, Fish Pulusu, Mixed Biryani.
- **Hak Specials (12 items):** Rajashekar Rice, Sai Kiran Samosas, Narendra Butter Naan, Sudharshan Sambal, Pratheep Paneer Tikka, Sanjana Sambhar Rice, Pavithra Prawns Thokku, Rohini Roast, Mahima Mango Curry, Naveen Natukodi Pulusu, Abishek Appalam, Sanketh Smoors.
- **100% Direct In-House Delivery:** No third-party apps (Swiggy/Zomato removed).
- **Strict Server-Side Pricing & Payment Security:** All totals (subtotal, 5% GST, delivery fee) are recomputed exclusively on the backend from DB values. Razorpay signatures and webhooks use HMAC-SHA256 verification and `webhook_events.event_id` idempotency.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Language | Python 3.10+ |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Templating | Jinja2 |
| Database | SQLAlchemy ORM + SQLite (PostgreSQL supported) |
| Validation | Pydantic v2 |
| Payments | Razorpay (UPI, Cards, Netbanking, Wallets) |
| Security | PBKDF2-SHA256 password hashing, HMAC-SHA256 payment/webhook verification |
| Frontend | HTML5, CSS3, Vanilla JavaScript |

## 1. Local Setup

```bash
cd prahak
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

## 2. Seed Database

```bash
python -m app.seed
```

This creates `prahak.db` and seeds all **18 menu items** (6 Godavari Specials + 12 Hak Specials).

## 3. Run the Server

```bash
uvicorn app.main:app --reload --port 8000
```

Open:
- Website: `http://127.0.0.1:8000/`
- Checkout: `http://127.0.0.1:8000/checkout`
- API Docs: `http://127.0.0.1:8000/docs`

## 4. Testing Razorpay Flow

### Option A: Mock Mode (Default)
Keep `PAYMENT_MOCK_MODE=true` in `.env`. On `/checkout`, clicking **Pay Now** launches a simulated payment modal so you can test both `/payment/success` and `/payment/failed` end-to-end without API keys.

### Option B: Razorpay Test Keys
1. Set `PAYMENT_MOCK_MODE=false` in `.env`.
2. Fill in `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, and `RAZORPAY_WEBHOOK_SECRET` from your Razorpay Test Dashboard.
3. Restart `uvicorn` and test UPI/Card flows using Razorpay test cards.

## 5. Key API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/menu?category=&dietary_tag=` | List available Godavari & Hak Specials |
| `POST` | `/api/reservations` | Create validated table reservation |
| `GET` | `/api/reservations` | List reservations (`X-Admin-Key` header required) |
| `POST` | `/api/orders` | Create order (server recomputes subtotal, 5% GST, delivery fee) |
| `GET` | `/api/orders/{order_id}` | Fetch order details |
| `POST` | `/api/payments/create-order` | Create Razorpay / mock payment order |
| `POST` | `/api/payments/verify` | Verify HMAC-SHA256 payment signature |
| `POST` | `/api/payments/webhook` | Idempotent Razorpay webhook receiver |

## 6. Switching to PostgreSQL

Change `DATABASE_URL` in `.env` to:
```env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/prahak
```
And install `psycopg2-binary`.
