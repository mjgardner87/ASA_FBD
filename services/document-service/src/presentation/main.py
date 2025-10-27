"""
FastAPI application factory for Document Service.

This module creates and configures the FastAPI application with:
- Middleware for auth, tenant isolation, logging, error handling
- API routes for documents and analysis
- Health check endpoints
- OpenAPI documentation
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# from src.config.settings import get_settings
# from src.presentation.api.v1.routes import documents, analysis, health
# from src.presentation.middleware.auth import AuthMiddleware
# from src.presentation.middleware.tenant import TenantMiddleware
# from src.presentation.middleware.logging import LoggingMiddleware
# from src.presentation.middleware.error_handler import ErrorHandlerMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan manager.

    Handles startup and shutdown:
    - Initialize database connections
    - Initialize Redis connections
    - Initialize AI service clients
    - Setup logging
    - Cleanup on shutdown
    """
    # Startup
    # logger.info("Starting Document Service")
    # await init_database()
    # await init_redis()
    # await init_ai_client()

    yield

    # Shutdown
    # logger.info("Shutting down Document Service")
    # await cleanup_database()
    # await cleanup_redis()


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.

    Returns:
        Configured FastAPI application instance
    """
    # settings = get_settings()

    app = FastAPI(
        title="ASDEFCON Document Service",
        description="Document management and AI-powered analysis service",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure from settings
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Custom middleware (order matters!)
    # app.add_middleware(ErrorHandlerMiddleware)
    # app.add_middleware(LoggingMiddleware)
    # app.add_middleware(TenantMiddleware)
    # app.add_middleware(AuthMiddleware)

    # Include routers
    # app.include_router(health.router, tags=["health"])
    # app.include_router(
    #     documents.router,
    #     prefix="/api/v1/documents",
    #     tags=["documents"],
    # )
    # app.include_router(
    #     analysis.router,
    #     prefix="/api/v1/analysis",
    #     tags=["analysis"],
    # )

    # Placeholder health endpoint
    @app.get("/health")
    async def health() -> dict[str, str]:
        """Basic health check."""
        return {"status": "healthy", "service": "document-service"}

    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)
