"""
Main FastAPI application
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime
import os
from typing import Dict, Any

from app.api import health, images, generation, styles, gemini, multi_format
from app.core.config import settings
from app.core.logging import setup_logging

# Setup logging
logger = setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    logger.info(f"Starting Portrait Generator API at {datetime.now()}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug Mode: {settings.DEBUG}")

    # Startup tasks
    # TODO: Initialize database connection
    # TODO: Initialize cache connection
    # TODO: Load AI models

    yield

    # Shutdown tasks
    logger.info(f"Shutting down Portrait Generator API at {datetime.now()}")
    # TODO: Close database connections
    # TODO: Clear cache
    # TODO: Cleanup resources

# Create FastAPI app
app = FastAPI(
    title="Portrait Generator API",
    description="韓國拍貼機風格的 AI 形象照生成器 - Transform your selfies into professional portraits in 30 seconds",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host Middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global exception handler for unhandled errors"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)

    if settings.DEBUG:
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal Server Error",
                "detail": str(exc),
                "type": type(exc).__name__
            }
        )

    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred. Please try again later."
        }
    )

# Root endpoint
@app.get("/", tags=["Root"])
async def root() -> Dict[str, Any]:
    """Root endpoint - API information"""
    return {
        "name": "Portrait Generator API",
        "version": "1.0.0",
        "description": "AI-powered portrait generation service",
        "status": "operational",
        "timestamp": datetime.now().isoformat()
    }

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(images.router, prefix="/api/v1", tags=["Images"])
app.include_router(generation.router, prefix="/api/v1", tags=["Generation"])
app.include_router(styles.router, prefix="/api/v1", tags=["Styles"])
app.include_router(gemini.router, prefix="/api/v1", tags=["Gemini"])
app.include_router(multi_format.router, prefix="/api/v1", tags=["Multi-Format"])

# Metrics endpoint (Prometheus)
@app.get("/metrics", tags=["Monitoring"])
async def metrics():
    """Prometheus metrics endpoint"""
    # TODO: Implement Prometheus metrics
    return {"status": "metrics endpoint - to be implemented"}

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info" if settings.DEBUG else "warning",
    )