"""
Health check endpoints
"""

from fastapi import APIRouter
from datetime import datetime
import psutil
import platform
from typing import Dict, Any

from app.core.config import settings

router = APIRouter()

@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Portrait Generator API",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }

@router.get("/health/detailed")
async def detailed_health_check() -> Dict[str, Any]:
    """Detailed health check with system information"""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": {
            "name": "Portrait Generator API",
            "version": settings.VERSION,
            "environment": settings.ENVIRONMENT
        },
        "system": {
            "platform": platform.system(),
            "python_version": platform.python_version(),
            "processor": platform.processor()
        },
        "resources": {
            "cpu": {
                "usage_percent": cpu_percent,
                "cores": psutil.cpu_count()
            },
            "memory": {
                "total_gb": round(memory.total / (1024**3), 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2),
                "percent": memory.percent
            },
            "disk": {
                "total_gb": round(disk.total / (1024**3), 2),
                "used_gb": round(disk.used / (1024**3), 2),
                "free_gb": round(disk.free / (1024**3), 2),
                "percent": disk.percent
            }
        },
        "services": {
            "database": await check_database(),
            "redis": await check_redis(),
            "gemini_api": await check_gemini_api()
        }
    }

@router.get("/health/ready")
async def readiness_check() -> Dict[str, Any]:
    """Readiness check for container orchestration"""
    checks = {
        "database": await check_database(),
        "cache": await check_redis(),
        "gemini_api": await check_gemini_api(),
        "storage": check_storage()
    }

    all_ready = all(checks.values())

    return {
        "ready": all_ready,
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/health/live")
async def liveness_check() -> Dict[str, str]:
    """Liveness check for container orchestration"""
    return {
        "status": "alive",
        "timestamp": datetime.now().isoformat()
    }

# Helper functions
async def check_database() -> bool:
    """Check database connectivity"""
    # TODO: Implement actual database check
    return True

async def check_redis() -> bool:
    """Check Redis connectivity"""
    # TODO: Implement actual Redis check
    return True

async def check_gemini_api() -> bool:
    """Check Gemini API availability"""
    # TODO: Implement actual Gemini API check
    return True

def check_storage() -> bool:
    """Check if storage directories are accessible"""
    try:
        # Check if upload and output directories are writable
        settings.UPLOAD_PATH.touch(".test", exist_ok=True)
        (settings.UPLOAD_PATH / ".test").unlink(missing_ok=True)

        settings.OUTPUT_PATH.touch(".test", exist_ok=True)
        (settings.OUTPUT_PATH / ".test").unlink(missing_ok=True)

        return True
    except Exception:
        return False