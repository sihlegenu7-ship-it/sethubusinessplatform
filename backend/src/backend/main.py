import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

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

if settings.uses_default_credentials():
    if settings.is_production:
        raise RuntimeError("SECRET_KEY and ADMIN_PASSWORD must be set in backend/.env outside development.")
    logging.warning("Using the default SECRET_KEY and/or ADMIN_PASSWORD. Set them in backend/.env.")

if settings.is_production:
    if len(settings.admin_password) < 12 or len(settings.secret_key) < 32:
        raise RuntimeError("In production ADMIN_PASSWORD needs 12+ characters and SECRET_KEY 32+ characters.")
    if all("localhost" in origin or "127.0.0.1" in origin for origin in settings.cors_origin_list):
        logging.warning("CORS_ORIGINS only allows local origins; set it to the public frontend URL.")
    if settings.database_url.startswith("sqlite"):
        logging.warning("Using SQLite in production: data only persists if the file is on persistent storage.")

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Core backend for the Sethu's Studio prototype.",
    # Interactive API docs are for local development only.
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)


# Registered before CORS so it sits inside it: unhandled errors become JSON 500s that still
# carry CORS headers, letting the browser app read them instead of seeing a network failure.
@app.middleware("http")
async def handle_unexpected_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logging.exception("Unhandled error during %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Internal server error."})


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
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
