"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI

from app.api.admin import router as admin_router
from app.config.settings import get_settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="2.0.0")
    app.include_router(admin_router)

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        """Health check endpoint for orchestration systems."""
        return {"status": "ok"}

    return app


app = create_app()
