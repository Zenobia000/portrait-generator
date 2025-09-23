"""
Portrait generation endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from typing import Dict, Any
from datetime import datetime
import uuid
import asyncio
from pathlib import Path
import shutil

from app.models.schemas import (
    GenerationRequest,
    GenerationResponse,
    GenerationResult,
    GenerationStatus
)
from app.core.config import settings
from app.core.logging import logger
from app.services.generation_service import GenerationService
from app.services.gemini_image_service import GeminiImageService

router = APIRouter(prefix="/generation")

# In-memory task storage (replace with Redis in production)
generation_tasks: Dict[str, Dict[str, Any]] = {}
generation_service = GenerationService()
gemini_image_service = GeminiImageService()

@router.post("/generate", response_model=GenerationResponse)
async def generate_portrait(
    request: GenerationRequest,
    background_tasks: BackgroundTasks
) -> GenerationResponse:
    """
    Start portrait generation process

    This is an asynchronous endpoint that returns a task ID immediately.
    The actual generation happens in the background.
    """

    # Validate image exists
    # TODO: Check if image_id exists in storage

    # Generate task ID
    task_id = str(uuid.uuid4())

    # Initialize task status
    generation_tasks[task_id] = {
        "status": GenerationStatus.PENDING,
        "created_at": datetime.now(),
        "request": request.dict(),
        "progress": 0,
        "stage": "initializing",
        "result": None,
        "error": None
    }

    # Add background task
    background_tasks.add_task(
        process_generation,
        task_id,
        request
    )

    logger.info(f"Generation task created: {task_id} for style: {request.style}")

    return GenerationResponse(
        task_id=task_id,
        status=GenerationStatus.PENDING,
        message=f"Generation task created. Style: {request.style.value}",
        estimated_time=25,  # Average generation time
        created_at=datetime.now()
    )

async def process_generation(task_id: str, request: GenerationRequest):
    """
    Background task to process portrait generation

    Stages:
    1. Load and validate image
    2. Preprocess
    3. Generate with AI
    4. Post-process
    5. Save result
    """
    try:
        # Update status to processing
        generation_tasks[task_id]["status"] = GenerationStatus.PROCESSING
        generation_tasks[task_id]["stage"] = "loading_image"
        generation_tasks[task_id]["progress"] = 10

        # Simulate stage progression
        stages = [
            ("preprocessing", 20, 3),
            ("face_analysis", 35, 2),
            ("ai_generation", 60, 10),
            ("post_processing", 85, 3),
            ("finalizing", 95, 1)
        ]

        for stage_name, progress, duration in stages:
            generation_tasks[task_id]["stage"] = stage_name
            generation_tasks[task_id]["progress"] = progress
            await asyncio.sleep(duration)  # Simulate processing time

        # Real AI generation with Gemini 2.5 Flash Image
        generation_tasks[task_id]["stage"] = "ai_generation"
        generation_tasks[task_id]["progress"] = 60

        # Get the uploaded image path
        upload_path = Path(settings.UPLOAD_PATH) / f"{request.image_id}.jpg"
        if not upload_path.exists():
            # Try other extensions
            for ext in ["png", "jpeg", "webp"]:
                alt_path = Path(settings.UPLOAD_PATH) / f"{request.image_id}.{ext}"
                if alt_path.exists():
                    upload_path = alt_path
                    break
            else:
                raise Exception(f"Source image not found: {request.image_id}")

        # Generate styled portrait with Gemini
        generation_result = await gemini_image_service.generate_styled_portrait(
            image_path=str(upload_path),
            style=request.style,
            enhancement_level=request.enhancement_level,
            custom_prompt=request.custom_prompt
        )

        result_id = str(uuid.uuid4())
        output_path = Path(settings.OUTPUT_PATH) / f"{result_id}.jpg"

        if generation_result["success"]:
            if generation_result.get("generated_image_data"):
                # Save the real generated image
                success = await gemini_image_service.save_generated_image(
                    generation_result["generated_image_data"],
                    str(output_path)
                )
                if not success:
                    raise Exception("Failed to save generated image")
                logger.info(f"Real AI generation saved to {output_path}")
            else:
                # Mock mode: copy and enhance the original uploaded image
                logger.info("Running in mock mode - using original image as result")

                # Try to copy the uploaded image as the result
                if upload_path.exists():
                    shutil.copy(upload_path, output_path)
                    logger.info(f"Mock mode: Copied uploaded image to {output_path}")
                else:
                    # Fallback to sample image
                    source_image_path = Path("sunny.jpg")
                    if source_image_path.is_file():
                        shutil.copy(source_image_path, output_path)
                        logger.info(f"Mock mode: Copied sample image to {output_path}")
                    else:
                        # Create placeholder
                        output_path.touch()
                        logger.warning("Mock mode: Created placeholder file")
        else:
            error_msg = generation_result.get("error", "Generation failed")
            raise Exception(f"Generation failed: {error_msg}")

        generation_tasks[task_id]["status"] = GenerationStatus.COMPLETED
        generation_tasks[task_id]["progress"] = 100
        generation_tasks[task_id]["stage"] = "completed"
        # Generate full URL for frontend
        base_url = "http://localhost:8001"  # TODO: Get from settings
        result_url = f"{base_url}/api/v1/images/results/{result_id}"

        generation_tasks[task_id]["result"] = {
            "image_id": result_id,
            "url": result_url,
            "download_url": result_url  # Simplified for now
        }
        generation_tasks[task_id]["completed_at"] = datetime.now()

        # Calculate processing time
        created_at = generation_tasks[task_id]["created_at"]
        completed_at = generation_tasks[task_id]["completed_at"]
        processing_time = (completed_at - created_at).total_seconds()
        generation_tasks[task_id]["processing_time"] = processing_time

        logger.success(f"Generation completed: {task_id} in {processing_time:.1f}s")

    except Exception as e:
        logger.error(f"Generation failed for task {task_id}: {e}")
        generation_tasks[task_id]["status"] = GenerationStatus.FAILED
        generation_tasks[task_id]["error"] = str(e)
        generation_tasks[task_id]["completed_at"] = datetime.now()

@router.get("/status/{task_id}", response_model=GenerationResult)
async def get_generation_status(task_id: str) -> GenerationResult:
    """
    Get the status of a generation task

    Returns current progress, stage, and result if completed
    """

    if task_id not in generation_tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task = generation_tasks[task_id]

    return GenerationResult(
        task_id=task_id,
        status=task["status"],
        progress=task.get("progress", 0),
        stage=task.get("stage"),
        result_url=task["result"]["url"] if task.get("result") else None,
        error_message=task.get("error"),
        created_at=task["created_at"],
        completed_at=task.get("completed_at"),
        processing_time=task.get("processing_time")
    )

@router.post("/regenerate/{task_id}")
async def regenerate_portrait(
    task_id: str,
    background_tasks: BackgroundTasks
) -> GenerationResponse:
    """
    Regenerate portrait with same settings

    Useful when user wants to try again with same parameters
    """

    if task_id not in generation_tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Original task not found"
        )

    # Get original request
    original_task = generation_tasks[task_id]
    original_request = GenerationRequest(**original_task["request"])

    # Create new generation task
    return await generate_portrait(original_request, background_tasks)

@router.post("/cancel/{task_id}")
async def cancel_generation(task_id: str) -> Dict[str, Any]:
    """
    Cancel a pending or processing generation task
    """

    if task_id not in generation_tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task = generation_tasks[task_id]

    if task["status"] in [GenerationStatus.COMPLETED, GenerationStatus.FAILED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel task in {task['status']} status"
        )

    # Mark as cancelled (failed)
    task["status"] = GenerationStatus.FAILED
    task["error"] = "Cancelled by user"
    task["completed_at"] = datetime.now()

    logger.info(f"Generation task cancelled: {task_id}")

    return {
        "success": True,
        "message": "Task cancelled successfully",
        "task_id": task_id
    }

@router.get("/queue")
async def get_queue_status() -> Dict[str, Any]:
    """
    Get current generation queue status

    Returns information about pending and processing tasks
    """

    pending_tasks = [
        task_id for task_id, task in generation_tasks.items()
        if task["status"] == GenerationStatus.PENDING
    ]

    processing_tasks = [
        task_id for task_id, task in generation_tasks.items()
        if task["status"] == GenerationStatus.PROCESSING
    ]

    completed_tasks = [
        task_id for task_id, task in generation_tasks.items()
        if task["status"] == GenerationStatus.COMPLETED
    ]

    failed_tasks = [
        task_id for task_id, task in generation_tasks.items()
        if task["status"] == GenerationStatus.FAILED
    ]

    return {
        "queue_size": len(pending_tasks),
        "processing": len(processing_tasks),
        "completed": len(completed_tasks),
        "failed": len(failed_tasks),
        "total": len(generation_tasks),
        "pending_tasks": pending_tasks[:10],  # First 10
        "processing_tasks": processing_tasks,
        "estimated_wait_time": len(pending_tasks) * 25  # seconds
    }

@router.delete("/clear-completed")
async def clear_completed_tasks() -> Dict[str, Any]:
    """
    Clear completed and failed tasks from memory

    Useful for cleanup in development
    """

    tasks_to_remove = [
        task_id for task_id, task in generation_tasks.items()
        if task["status"] in [GenerationStatus.COMPLETED, GenerationStatus.FAILED]
    ]

    for task_id in tasks_to_remove:
        del generation_tasks[task_id]

    logger.info(f"Cleared {len(tasks_to_remove)} completed/failed tasks")

    return {
        "success": True,
        "cleared": len(tasks_to_remove),
        "remaining": len(generation_tasks)
    }