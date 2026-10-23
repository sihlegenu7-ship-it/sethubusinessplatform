import os

import uvicorn

from .config import get_settings
from .main import app

if __name__ == "__main__":
    # Hosts such as Render provide the port in $PORT; auto-reload is for local development only.
    uvicorn.run(
        "backend.main:app" if not get_settings().is_production else app,
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "8000")),
        reload=not get_settings().is_production,
    )
