# Sethu's Studio

This repository contains the initial foundation for a mobile-first prototype for Sethu's beauty business.

## Tech stack

- Frontend: Vue 3 + TypeScript + Vite + Vuetify 3 + Vue Router
- Backend: FastAPI + Pydantic + SQLAlchemy + Alembic + PostgreSQL
- Dependency management: uv for Python

## Project structure

- `frontend/` – customer-facing Vue app
- `backend/` – FastAPI API server
- `.env.example` – shared environment example

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev -- --host 0.0.0.0
```

The app runs at http://localhost:5173.

## Backend setup

```bash
cd backend
python -m uv sync
cp .env.example .env
python -m uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

The API runs at http://localhost:8000.

## Basic health check

```bash
curl http://localhost:8000/api/health
```

Expected response:

```json
{"status":"ok","message":"Sethu's Studio backend is running."}
```

## Environment variables

### Frontend

Create `frontend/.env` from `frontend/.env.example`:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

### Backend

Create `backend/.env` from `backend/.env.example`:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/sethu_business_platform
SECRET_KEY=change-me-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Notes

- This is the Phase 1 foundation only.
- Database models, bookings, lookbook, and auth are intentionally not implemented yet.
- The API health endpoint is in place to confirm the backend is running correctly.
