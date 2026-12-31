# Deployment Guide — Prahak

This guide deploys the app to **Render** (free tier) in ~10 minutes. No credit card required.

## Project Analysis (what the host needs to know)

| Item | Value |
| --- | --- |
| Runtime | Python 3.10+ |
| Framework | FastAPI (ASGI) |
| Start command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Port | Provided by host via `$PORT` env var |
| Database | SQLite by default (auto-created + seeded on first boot). PostgreSQL supported via `DATABASE_URL`. |
| Static files | Served by FastAPI from `app/static` (no extra config) |
| Templates | Jinja2 from `app/templates` |
| Migrations | None — `Base.metadata.create_all()` + seed run automatically on startup |

> **Important:** the free Render tier uses **ephemeral disk** — the SQLite file resets on every deploy/restart. That's fine for a demo. For persistent data, attach a free PostgreSQL database (see "Option B").

---

## Option A — Render Free Web Service (recommended)

### 1. Push your code to GitHub
Already done — repo: `https://github.com/Dibhakvighram/Prahak`

### 2. Create the service
1. Go to https://render.com → sign up (free).
2. Click **New → Web Service**.
3. Connect your GitHub account and select the `Prahak` repo.
4. Configure:

   | Setting | Value |
   | --- | --- |
   | Name | `prahak` (or any) |
   | Region | Closest to you (e.g. Singapore / Oregon) |
   | Branch | `main` |
   | Runtime | `Python 3` |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

### 3. Environment variables
Under **Environment → Environment Variables**, add:

```env
APP_ENV=production
SECRET_KEY=<generate-a-long-random-string>
ADMIN_API_KEY=<generate-another-random-string>
DATABASE_URL=sqlite:////tmp/prahak.db
PAYMENT_MOCK_MODE=true
GST_RATE_PERCENT=5
DELIVERY_FEE_PAISE=4900
FREE_DELIVERY_THRESHOLD_PAISE=99900
```

Generate secrets locally:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Notes:
- `DATABASE_URL=sqlite:////tmp/prahak.db` — use `/tmp` on Render (the only writable path on free tier).
- `PAYMENT_MOCK_MODE=true` keeps Razorpay in mock mode — no keys needed.
- To accept real payments later, set `PAYMENT_MOCK_MODE=false` and add `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`.

### 4. Deploy
Click **Create Web Service**. Render installs deps, runs the start command, and gives you a URL like `https://prahak.onrender.com`.

First request may take ~30–60s (free services spin down after inactivity — subsequent requests wake them up).

### 5. Verify
- Site: `https://<your-app>.onrender.com/` → redirects to `/login`
- API docs: `https://<your-app>.onrender.com/docs`
- Login: `guest@prahak.in` / `prahak123`
- Seed runs automatically — 18 menu items appear on first load.

---

## Option B — Render + Free PostgreSQL (persistent data)

1. In Render dashboard: **New → PostgreSQL** → free plan → create.
2. Copy the **Internal Database URL** (looks like `postgresql://user:pass@dpg-xxx-a.oregon-postgres.render.com/dbname`).
3. Add `psycopg2-binary` to `requirements.txt` and push.
4. Set env var:
   ```env
   DATABASE_URL=postgresql://user:pass@host:5432/dbname
   ```
5. Redeploy. Tables + seed data are created automatically.

> Render's free Postgres expires after 30 days — recreate and re-point `DATABASE_URL` when it lapses, or export/import data.

---

## Option C — Other free hosts

- **PythonAnywhere** (free): upload the folder, create a WSGI/uvicorn web app, set env vars in the Web tab. Free tier has no always-on guarantee and outbound internet restrictions.
- **Koyeb / Fly.io**: similar flow; Fly.io requires a card on file.
- **Hugging Face Spaces**: works for demos via the Docker/SDK, but cold starts and resource limits apply.

---

## Environment Variables Reference

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `DATABASE_URL` | Yes (prod) | `sqlite:///./prahak.db` | SQLAlchemy DB URL |
| `APP_ENV` | No | `development` | Set `production` |
| `SECRET_KEY` | Yes (prod) | dev placeholder | Session/JWT signing secret |
| `ADMIN_API_KEY` | Yes (prod) | dev placeholder | Header key for admin reservation endpoints |
| `PAYMENT_MOCK_MODE` | No | `true` | `true` = simulated payments, no Razorpay keys needed |
| `RAZORPAY_KEY_ID` | If real payments | — | Razorpay public key |
| `RAZORPAY_KEY_SECRET` | If real payments | — | Razorpay secret |
| `RAZORPAY_WEBHOOK_SECRET` | If real payments | — | Webhook HMAC secret |
| `GST_RATE_PERCENT` | No | `5` | GST percent |
| `DELIVERY_FEE_PAISE` | No | `4900` | Delivery fee in paise (₹49) |
| `FREE_DELIVERY_THRESHOLD_PAISE` | No | `99900` | Free delivery above ₹999 |

## Troubleshooting

- **App won't start / `ModuleNotFoundError`** — build command must be `pip install -r requirements.txt`; ensure you're in the repo root (where `requirements.txt` lives).
- **500 on first load** — check logs; usually a bad `DATABASE_URL` (SQLite path not writable → use `/tmp/prahak.db`).
- **Payments stuck** — confirm `PAYMENT_MOCK_MODE=true`, or set real Razorpay keys and `false`.
- **Cold start delay** — free tier sleeps after ~15 min idle; first request takes ~30–60s. This is normal.
