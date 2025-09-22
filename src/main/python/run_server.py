"""
Simple server runner for testing
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    try:
        import uvicorn
        from app.main import app

        print("Starting Portrait Generator API...")
        print("API Documentation: http://localhost:8000/api/docs")
        print("Health Check: http://localhost:8000/api/v1/health")
        print("\nPress Ctrl+C to stop the server\n")

        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info"
        )
    except ImportError as e:
        print(f"Missing dependency: {e}")
        print("\nPlease install required packages:")
        print("pip install fastapi uvicorn python-multipart pillow aiofiles pydantic pydantic-settings python-dotenv psutil")
    except Exception as e:
        print(f"Error starting server: {e}")