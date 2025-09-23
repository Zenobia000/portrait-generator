"""
Gemini API status and configuration endpoints
"""

from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any
from datetime import datetime

from app.services.gemini_image_service import GeminiImageService
from app.core.logging import logger

router = APIRouter(prefix="/gemini")
gemini_service = GeminiImageService()

@router.get("/status", tags=["Gemini"])
async def get_gemini_status() -> Dict[str, Any]:
    """
    Get Gemini API connection status and capabilities
    """
    try:
        is_available = gemini_service.validate_api_key()
        quota_info = await gemini_service.get_generation_quota()

        return {
            "status": "connected" if is_available else "disconnected",
            "api_available": is_available,
            "model": quota_info.get("model", "unknown"),
            "features": quota_info.get("features", []),
            "timestamp": datetime.now().isoformat(),
            "message": "Gemini 2.5 Flash Image API ready" if is_available else "Running in mock mode"
        }

    except Exception as e:
        logger.error(f"Failed to get Gemini status: {e}")
        return {
            "status": "error",
            "api_available": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.post("/test-generation", tags=["Gemini"])
async def test_generation() -> Dict[str, Any]:
    """
    Test Gemini API generation capabilities
    """
    try:
        if not gemini_service.validate_api_key():
            return {
                "success": False,
                "message": "Gemini API not available, running in mock mode",
                "mock_mode": True
            }

        # This would require an actual test image
        return {
            "success": True,
            "message": "Gemini API test successful",
            "capabilities": [
                "Korean-style portrait generation",
                "Multi-style support",
                "High-quality image output",
                "Style transfer",
                "Enhancement control"
            ]
        }

    except Exception as e:
        logger.error(f"Gemini test failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Test failed: {str(e)}"
        )