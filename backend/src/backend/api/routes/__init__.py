from .appointments import router as appointments_router
from .customers import router as customers_router
from .health import router as health_router
from .looks import router as looks_router
from .services import router as services_router

__all__ = ["appointments_router", "customers_router", "health_router", "looks_router", "services_router"]
