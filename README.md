# Security Dashboard (HENNGE Style)

Real-time login monitoring dashboard with TOTP-based Multi-Factor Authentication. Built for cloud security focus with a manually implemented RFC 6238 TOTP engine.

## Tech Stack

- **Backend:** Python, FastAPI, PostgreSQL (async), manual RFC 6238 TOTP
- **Frontend:** Vue 3, TypeScript, Pinia, Vite
- **Real-time:** WebSocket for live login attempt updates

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (or use Supabase/Railway free tier)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your DATABASE_URL and JWT_SECRET
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

### Database

Ensure PostgreSQL is running. The app creates tables on startup via `init_db()`. For production, use Alembic:

```bash
cd backend
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

## Deployment

| Component | Service | Notes |
|-----------|---------|-------|
| Backend | Render, Railway | Set env: DATABASE_URL, JWT_SECRET, CORS_ORIGINS |
| Frontend | Vercel, Netlify | Set VITE_API_URL to backend URL |
| Database | Supabase, Railway | Free tier PostgreSQL |

### Docker

```bash
cd backend
docker build -t security-dashboard-api .
docker run -p 8000:8000 -e DATABASE_URL=... -e JWT_SECRET=... security-dashboard-api
```

## Features

- User registration and login
- Manual RFC 6238 TOTP (no pyotp library)
- MFA setup with QR code
- Login attempt logging (success/fail, IP, user-agent)
- Real-time dashboard via WebSocket
- Rate limiting on login (5/min per IP)
- Argon2 password hashing, encrypted MFA secrets at rest

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Create account |
| POST | /api/auth/login | Login (returns MFA required or JWT) |
| POST | /api/auth/login/mfa | Verify TOTP, return JWT |
| GET | /api/auth/me | Current user (requires auth) |
| GET | /api/mfa/setup | MFA enrollment (QR URI, secret) |
| POST | /api/mfa/verify | Enable MFA |
| GET | /api/dashboard/attempts | Paginated login attempts |
| GET | /api/dashboard/stats | Success/fail counts |
| WS | /ws/dashboard | Real-time login attempt stream |
