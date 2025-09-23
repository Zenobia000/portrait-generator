"""
Image upload and management endpoints
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, status
from fastapi.responses import FileResponse, StreamingResponse
from typing import Optional, Dict, Any
from PIL import Image
import io
import hashlib
from datetime import datetime
from pathlib import Path
import uuid

from app.core.config import settings
from app.core.logging import logger
from app.services.image_processor import ImageProcessor
from app.models.schemas import ImageUploadResponse, ImageInfo

router = APIRouter(prefix="/images")
image_processor = ImageProcessor()

# Ensure upload and output directories exist
Path(settings.UPLOAD_PATH).mkdir(parents=True, exist_ok=True)
Path(settings.OUTPUT_PATH).mkdir(parents=True, exist_ok=True)

@router.post("/upload", response_model=ImageUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    user_id: Optional[str] = None
) -> ImageUploadResponse:
    """
    Upload an image for portrait generation

    - Validates file format and size
    - Performs face detection
    - Returns image metadata
    """

    # Validate file extension
    file_extension = file.filename.split(".")[-1].lower() if file.filename else ""
    if file_extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Allowed formats: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )

    # Read file content
    contents = await file.read()

    # Validate file size
    if len(contents) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
        )

    try:
        # Open and validate image
        image = Image.open(io.BytesIO(contents))

        # Check image dimensions
        width, height = image.size
        # Temporarily disable minimum size restriction for testing
        # if width < settings.MIN_IMAGE_SIZE[0] or height < settings.MIN_IMAGE_SIZE[1]:
        #     raise HTTPException(
        #         status_code=status.HTTP_400_BAD_REQUEST,
        #         detail=f"Image too small. Minimum size: {settings.MIN_IMAGE_SIZE[0]}x{settings.MIN_IMAGE_SIZE[1]}"
        #     )

        if width > settings.MAX_IMAGE_SIZE[0] or height > settings.MAX_IMAGE_SIZE[1]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Image too large. Maximum size: {settings.MAX_IMAGE_SIZE[0]}x{settings.MAX_IMAGE_SIZE[1]}"
            )

        # Generate image hash and ID
        image_hash = hashlib.sha256(contents).hexdigest()
        image_id = str(uuid.uuid4())

        # Detect faces
        face_detection_result = await image_processor.detect_faces(image)

        if not face_detection_result["faces_detected"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No face detected in the image. Please upload a clear portrait photo."
            )

        # Temporary fix: Allow multiple faces but warn user
        if face_detection_result["face_count"] > 1:
            logger.warning(f"Multiple faces detected ({face_detection_result['face_count']}), will process the largest one")
            # In production, you might want to crop to the largest face
            # For now, we'll allow it to proceed for testing

        # Save original image
        save_path = settings.UPLOAD_PATH / f"{image_id}.{file_extension}"
        image.save(save_path, quality=95)

        # Create preprocessed version
        preprocessed_image = await image_processor.preprocess(image)
        preprocessed_path = settings.UPLOAD_PATH / f"{image_id}_preprocessed.png"
        preprocessed_image.save(preprocessed_path)

        logger.success(f"Image uploaded successfully: {image_id}")

        return ImageUploadResponse(
            success=True,
            message="Image uploaded successfully",
            image_id=image_id,
            image_info=ImageInfo(
                id=image_id,
                hash=image_hash,
                filename=file.filename or "uploaded_image",
                size=len(contents),
                dimensions=(width, height),
                format=image.format or file_extension.upper(),
                uploaded_at=datetime.now(),
                user_id=user_id,
                face_detected=True,
                face_count=face_detection_result["face_count"],
                face_confidence=face_detection_result["confidence"]
            )
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image upload: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process image: {str(e)}"
        )

@router.get("/{image_id}")
async def get_image(
    image_id: str,
    version: Optional[str] = "original"
) -> FileResponse:
    """
    Retrieve an uploaded image

    - version: "original" or "preprocessed"
    """

    # Find the image file
    if version == "preprocessed":
        image_path = settings.UPLOAD_PATH / f"{image_id}_preprocessed.png"
    else:
        # Try different extensions
        image_path = None
        for ext in settings.ALLOWED_EXTENSIONS:
            potential_path = settings.UPLOAD_PATH / f"{image_id}.{ext}"
            if potential_path.exists():
                image_path = potential_path
                break

    if not image_path or not image_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )

    return FileResponse(
        path=image_path,
        media_type="image/jpeg" if image_path.suffix in [".jpg", ".jpeg"] else f"image/{image_path.suffix[1:]}"
    )

@router.get("/{image_id}/info")
async def get_image_info(image_id: str) -> Dict[str, Any]:
    """Get image metadata"""

    # Find the image file
    image_path = None
    for ext in settings.ALLOWED_EXTENSIONS:
        potential_path = settings.UPLOAD_PATH / f"{image_id}.{ext}"
        if potential_path.exists():
            image_path = potential_path
            break

    if not image_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )

    # Load image and get info
    image = Image.open(image_path)
    file_stats = image_path.stat()

    return {
        "id": image_id,
        "filename": image_path.name,
        "size": file_stats.st_size,
        "dimensions": image.size,
        "format": image.format,
        "mode": image.mode,
        "uploaded_at": datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
        "modified_at": datetime.fromtimestamp(file_stats.st_mtime).isoformat()
    }

@router.delete("/{image_id}")
async def delete_image(image_id: str) -> Dict[str, Any]:
    """Delete an uploaded image"""

    deleted_files = []

    # Delete original and preprocessed versions
    for ext in settings.ALLOWED_EXTENSIONS:
        original_path = settings.UPLOAD_PATH / f"{image_id}.{ext}"
        if original_path.exists():
            original_path.unlink()
            deleted_files.append(str(original_path.name))

    preprocessed_path = settings.UPLOAD_PATH / f"{image_id}_preprocessed.png"
    if preprocessed_path.exists():
        preprocessed_path.unlink()
        deleted_files.append(str(preprocessed_path.name))

    if not deleted_files:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )

    logger.info(f"Deleted image files: {deleted_files}")

    return {
        "success": True,
        "message": "Image deleted successfully",
        "deleted_files": deleted_files
    }

@router.post("/{image_id}/validate")
async def validate_image(image_id: str) -> Dict[str, Any]:
    """
    Validate an image for portrait generation

    Checks:
    - Face detection
    - Image quality
    - Lighting conditions
    """

    # Find the image
    image_path = None
    for ext in settings.ALLOWED_EXTENSIONS:
        potential_path = settings.UPLOAD_PATH / f"{image_id}.{ext}"
        if potential_path.exists():
            image_path = potential_path
            break

    if not image_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )

    image = Image.open(image_path)

    # Perform validation
    validation_result = await image_processor.validate_for_generation(image)

    return {
        "valid": validation_result["is_valid"],
        "checks": validation_result["checks"],
        "recommendations": validation_result["recommendations"],
        "confidence": validation_result["confidence"]
    }

@router.get("/results/{image_id}", tags=["Images"])
async def get_result_image(
    image_id: str,
    format: Optional[str] = None
):
    """
    Retrieve a generated result image with optional format specification

    Args:
        image_id: The image identifier
        format: Optional format (jpg, png, zip, instagram, linkedin, facebook, etc.)
    """

    # Handle different format requests
    if format == "zip":
        # Create ZIP file with multiple formats dynamically
        import zipfile
        import tempfile
        import io
        from PIL import Image

        # Find the original image
        original_path = None
        for ext in ["jpg", "jpeg", "png"]:
            potential_path = Path(settings.OUTPUT_PATH) / f"{image_id}.{ext}"
            if potential_path.exists():
                original_path = potential_path
                break

        if not original_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Original image not found for {image_id}"
            )

        # Create temporary ZIP file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.zip') as temp_zip:
            with zipfile.ZipFile(temp_zip.name, 'w', zipfile.ZIP_DEFLATED) as zip_file:

                # Add original JPG
                zip_file.write(original_path, f"{image_id}_original.jpg")

                # Create and add PNG version (with transparency)
                try:
                    image = Image.open(original_path)
                    if image.mode != 'RGBA':
                        image = image.convert('RGBA')

                    # Save PNG to memory buffer then add to ZIP
                    png_buffer = io.BytesIO()
                    image.save(png_buffer, format='PNG', quality=95)
                    zip_file.writestr(f"{image_id}_transparent.png", png_buffer.getvalue())
                except Exception as e:
                    logger.warning(f"Failed to create PNG version: {e}")

                # Add different sized versions
                try:
                    # Instagram size (1080x1080)
                    instagram_img = image.resize((1080, 1080), Image.LANCZOS)
                    # Convert RGBA to RGB for JPEG compatibility
                    if instagram_img.mode == 'RGBA':
                        instagram_img = instagram_img.convert('RGB')
                    instagram_buffer = io.BytesIO()
                    instagram_img.save(instagram_buffer, format='JPEG', quality=95)
                    zip_file.writestr(f"{image_id}_instagram_1080x1080.jpg", instagram_buffer.getvalue())

                    # LinkedIn size (400x400)
                    linkedin_img = image.resize((400, 400), Image.LANCZOS)
                    # Convert RGBA to RGB for JPEG compatibility
                    if linkedin_img.mode == 'RGBA':
                        linkedin_img = linkedin_img.convert('RGB')
                    linkedin_buffer = io.BytesIO()
                    linkedin_img.save(linkedin_buffer, format='JPEG', quality=95)
                    zip_file.writestr(f"{image_id}_linkedin_400x400.jpg", linkedin_buffer.getvalue())

                    # ID Photo size (360x450 - 2寸)
                    id_img = image.resize((360, 450), Image.LANCZOS)
                    # Convert RGBA to RGB for JPEG compatibility
                    if id_img.mode == 'RGBA':
                        id_img = id_img.convert('RGB')
                    id_buffer = io.BytesIO()
                    id_img.save(id_buffer, format='JPEG', quality=95)
                    zip_file.writestr(f"{image_id}_id_photo_2inch.jpg", id_buffer.getvalue())

                except Exception as e:
                    logger.warning(f"Failed to create resized versions: {e}")

        # Return the ZIP file
        return FileResponse(
            temp_zip.name,
            media_type="application/zip",
            filename=f"portraits_{image_id}_all_formats.zip",
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET",
                "Access-Control-Allow-Headers": "*",
                "Cache-Control": "public, max-age=3600"
            }
        )

    elif format in ["instagram", "linkedin", "facebook", "id-photo"]:
        # Look for platform-specific formatted images
        platform_file = None
        for ext in ["jpg", "jpeg", "png"]:
            potential_path = Path(settings.OUTPUT_PATH) / f"{image_id}_{format}.{ext}"
            if potential_path.exists():
                platform_file = potential_path
                break

        if platform_file:
            media_type = "image/png" if platform_file.suffix == ".png" else "image/jpeg"
            return FileResponse(
                str(platform_file),
                media_type=media_type,
                filename=f"{image_id}_{format}{platform_file.suffix}",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET",
                    "Access-Control-Allow-Headers": "*",
                    "Cache-Control": "public, max-age=3600"
                }
            )

    # Handle PNG format conversion
    if format == "png":
        # Look for PNG version first, then convert from JPG if needed
        png_path = Path(settings.OUTPUT_PATH) / f"{image_id}.png"
        jpg_path = Path(settings.OUTPUT_PATH) / f"{image_id}.jpg"

        if png_path.exists():
            return FileResponse(
                str(png_path),
                media_type="image/png",
                filename=f"{image_id}.png",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "GET",
                    "Access-Control-Allow-Headers": "*",
                    "Cache-Control": "public, max-age=3600"
                }
            )
        elif jpg_path.exists():
            # Convert JPG to PNG on-the-fly
            try:
                from PIL import Image
                import io

                # Load and convert image
                image = Image.open(jpg_path)
                # Convert to RGBA for transparency support
                if image.mode != 'RGBA':
                    image = image.convert('RGBA')

                # Save as PNG to memory buffer
                img_buffer = io.BytesIO()
                image.save(img_buffer, format='PNG', quality=95)
                img_buffer.seek(0)

                return StreamingResponse(
                    io.BytesIO(img_buffer.read()),
                    media_type="image/png",
                    headers={
                        "Content-Disposition": f"attachment; filename={image_id}.png",
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Methods": "GET",
                        "Access-Control-Allow-Headers": "*",
                        "Cache-Control": "public, max-age=3600"
                    }
                )
            except Exception as e:
                logger.error(f"Failed to convert image to PNG: {e}")
                # Fall back to original file
                pass

    # Default: look for original generated image
    file_path = Path(settings.OUTPUT_PATH) / f"{image_id}.jpg"
    logger.debug(f"Serving result image from path: {file_path}")
    logger.info(f"Looking for result image: {image_id}")

    if not file_path.is_file():
        # Fallback for other extensions
        logger.debug(f"Primary file not found: {file_path}, checking alternative extensions")
        for ext in ["png", "jpeg", "webp"]:
            file_path_alt = Path(settings.OUTPUT_PATH) / f"{image_id}.{ext}"
            logger.debug(f"Checking alternative: {file_path_alt}")
            if file_path_alt.is_file():
                file_path = file_path_alt
                logger.debug(f"Found alternative file: {file_path}")
                break
        else:
            # List available files for debugging
            available_files = list(Path(settings.OUTPUT_PATH).glob("*.jpg")) + \
                            list(Path(settings.OUTPUT_PATH).glob("*.png")) + \
                            list(Path(settings.OUTPUT_PATH).glob("*.jpeg")) + \
                            list(Path(settings.OUTPUT_PATH).glob("*.webp"))
            logger.error(f"Result image not found for {image_id}. Available files: {[f.name for f in available_files]}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Result image not found for {image_id}"
            )

    # Determine media type and filename
    media_type = "image/png" if file_path.suffix == ".png" else "image/jpeg"

    # Fix filename logic - use proper extension based on actual file
    if format and format in ["jpg", "jpeg", "png"]:
        # For specific format requests, use the format as extension
        filename = f"{image_id}.{format}"
    else:
        # Use the actual file extension
        filename = f"{image_id}{file_path.suffix}"

    # Add CORS headers for download support
    return FileResponse(
        str(file_path),
        media_type=media_type,
        filename=filename,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET",
            "Access-Control-Allow-Headers": "*",
            "Cache-Control": "public, max-age=3600"
        }
    )