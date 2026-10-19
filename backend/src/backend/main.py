import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes.appointments import router as appointments_router
from .api.routes.auth import router as auth_router
from .api.routes.customers import router as customers_router
from .api.routes.health import router as health_router
from .api.routes.looks import router as looks_router
from .api.routes.services import router as services_router
from .config import get_settings
from .database import SessionLocal
from .services.seed import seed_looks, seed_services

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Core backend for the Sethu's Studio prototype.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(health_router)
app.include_router(services_router)
app.include_router(customers_router)
app.include_router(appointments_router)
app.include_router(looks_router)


@app.on_event("startup")
def seed_initial_services() -> None:
    db = SessionLocal()
    try:
        seed_services(db)
        seed_looks(db)
    except Exception as exc:  # pragma: no cover - DB may be unavailable during initial setup
        logging.warning("Skipping initial data seed because the database is unavailable or the tables are not ready yet: %s", exc)
    finally:
        db.close()


@app.get("/")
def root() -> dict[str, str]:
    return {
        "app": settings.app_name,
        "status": "ok",
    }
