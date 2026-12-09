import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.routes.health import router as health_router
from app.api.v1.routes.learning_path import router as learning_path_router
from app.api.v1.routes.ask import router as ask_router
from app.api.v1.routes.curriculum import router as curriculum_router
from app.api.v1.routes.models import router as models_router
from app.api.v1.routes.chat import router as chat_router
from app.api.v1.routes.hermes import router as hermes_router


def configure_logging() -> None:
    """Give the `app.*` loggers a handler: uvicorn only configures its own loggers, so without
    this every INFO line of ours (such as the per-Ask metrics) is silently dropped."""
    app_logger = logging.getLogger("app")
    if not any(getattr(h, "_ambis", False) for h in app_logger.handlers):
        handler = logging.StreamHandler()
        handler._ambis = True  # type: ignore[attr-defined]
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        app_logger.addHandler(handler)
    level = logging.getLevelName(settings.log_level.upper())
    app_logger.setLevel(level if isinstance(level, int) else logging.INFO)


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(
        title=settings.app_name,
        description="Ambis.in Backend API - Learning Path & Ask Mode with Multi-AI",
        version="0.2.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, prefix=settings.api_v1_prefix)
    app.include_router(learning_path_router, prefix=settings.api_v1_prefix)
    app.include_router(curriculum_router, prefix=settings.api_v1_prefix)
    app.include_router(ask_router, prefix=settings.api_v1_prefix)
    app.include_router(models_router, prefix=settings.api_v1_prefix)
    app.include_router(chat_router, prefix=settings.api_v1_prefix)
    app.include_router(hermes_router, prefix=settings.api_v1_prefix)

    @app.get("/")
    async def root():
        return {"message": "ambis.in API v0.2.0 - Multi-AI enabled", "docs": "/docs"}

    return app


app = create_app()
