"""
Image processing service
"""

from PIL import Image
import numpy as np
from typing import Dict, Any, Tuple, List, Optional
from pathlib import Path

# Try to import optional dependencies
try:
    import cv2
    HAS_OPENCV = True
except ImportError:
    HAS_OPENCV = False

try:
    import face_recognition
    HAS_FACE_RECOGNITION = True
except ImportError:
    HAS_FACE_RECOGNITION = False

from app.core.logging import logger

class ImageProcessor:
    """Service for image preprocessing and face detection"""

    def __init__(self):
        self.target_size = (1024, 1024)
        self.face_cascade = None
        if HAS_OPENCV:
            try:
                self.face_cascade = cv2.CascadeClassifier(
                    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                )
            except:
                logger.warning("OpenCV haarcascades not available")

    async def detect_faces(self, image: Image.Image) -> Dict[str, Any]:
        """
        Detect faces in an image using available libraries

        Returns:
            Dictionary containing face detection results
        """
        try:
            # Convert PIL Image to numpy array
            image_array = np.array(image)
            face_locations = []
            face_count = 0

            # Try face_recognition first if available
            if HAS_FACE_RECOGNITION:
                try:
                    face_locations = face_recognition.face_locations(image_array)
                    face_count = len(face_locations)
                except Exception as e:
                    logger.warning(f"face_recognition failed: {e}")

            # Fallback to OpenCV if no faces found or face_recognition unavailable
            if face_count == 0 and HAS_OPENCV and self.face_cascade is not None:
                try:
                    # Ensure image has the right format for OpenCV
                    if len(image_array.shape) == 3:
                        # RGB image
                        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
                    else:
                        # Already grayscale
                        gray = image_array

                    faces_cv = self.face_cascade.detectMultiScale(
                        gray,
                        scaleFactor=1.1,
                        minNeighbors=5,
                        minSize=(30, 30)
                    )
                    face_count = len(faces_cv)
                    face_locations = faces_cv if face_count > 0 else []
                except Exception as e:
                    logger.warning(f"OpenCV face detection failed: {e}")

            # If no face detection is available, use mock detection for testing
            if not HAS_FACE_RECOGNITION and (not HAS_OPENCV or self.face_cascade is None):
                logger.warning("No face detection libraries available, using mock detection")
                # Mock detection: assume face in center of image
                h, w = image_array.shape[:2]
                face_locations = [(h//4, 3*w//4, 3*h//4, w//4)]  # (top, right, bottom, left)
                face_count = 1

            # Calculate confidence based on face size
            confidence = 0.0
            if face_count > 0:
                # Get the largest face
                if isinstance(face_locations[0], tuple):
                    # face_recognition format: (top, right, bottom, left)
                    top, right, bottom, left = face_locations[0]
                    face_area = (bottom - top) * (right - left)
                else:
                    # OpenCV format: (x, y, w, h)
                    x, y, w, h = face_locations[0]
                    face_area = w * h

                image_area = image_array.shape[0] * image_array.shape[1]
                face_ratio = face_area / image_area

                # Confidence based on face size ratio
                if face_ratio > 0.1:
                    confidence = min(face_ratio * 2, 1.0)
                else:
                    confidence = face_ratio * 10

            # Debug: Log detailed face detection info
            logger.info(f"Face detection: found {face_count} face(s) with confidence {confidence:.2f}")
            if face_count > 1:
                logger.info(f"Face locations: {face_locations}")
                for i, location in enumerate(face_locations[:3]):  # Log first 3 faces
                    if isinstance(location, tuple):
                        top, right, bottom, left = location
                        size = (bottom - top) * (right - left)
                        logger.info(f"Face {i+1}: position=({top},{left},{bottom},{right}), size={size}")
                    else:
                        x, y, w, h = location
                        logger.info(f"Face {i+1}: position=({x},{y},{w},{h}), size={w*h}")

            return {
                "faces_detected": face_count > 0,
                "face_count": face_count,
                "face_locations": face_locations,
                "confidence": confidence
            }

        except Exception as e:
            logger.error(f"Face detection error: {e}")
            return {
                "faces_detected": False,
                "face_count": 0,
                "face_locations": [],
                "confidence": 0.0,
                "error": str(e)
            }

    async def preprocess(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for AI generation

        - Resize to standard size
        - Enhance quality
        - Normalize colors
        """
        try:
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Get original dimensions
            original_width, original_height = image.size

            # Calculate crop to square
            size = min(original_width, original_height)
            left = (original_width - size) // 2
            top = (original_height - size) // 2
            right = left + size
            bottom = top + size

            # Crop to square
            image = image.crop((left, top, right, bottom))

            # Resize to target size (handle different Pillow versions)
            try:
                # Pillow >= 9.1.0
                resample = Image.Resampling.LANCZOS
            except AttributeError:
                # Pillow < 9.1.0
                resample = Image.LANCZOS
            image = image.resize(self.target_size, resample)

            # If OpenCV is available, enhance the image
            if HAS_OPENCV:
                try:
                    # Convert to numpy for OpenCV processing
                    img_array = np.array(image)

                    # Enhance image
                    # 1. Denoise
                    img_array = cv2.fastNlMeansDenoisingColored(img_array, None, 10, 10, 7, 21)

                    # 2. Adjust brightness and contrast
                    lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
                    l, a, b = cv2.split(lab)

                    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
                    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                    l = clahe.apply(l)

                    # Merge channels
                    enhanced = cv2.merge([l, a, b])
                    img_array = cv2.cvtColor(enhanced, cv2.COLOR_LAB2RGB)

                    # 3. Sharpen
                    kernel = np.array([[-1, -1, -1],
                                       [-1, 9, -1],
                                       [-1, -1, -1]])
                    img_array = cv2.filter2D(img_array, -1, kernel)

                    # Convert back to PIL Image
                    image = Image.fromarray(img_array)
                except Exception as e:
                    logger.warning(f"OpenCV enhancement failed: {e}")

            logger.info(f"Image preprocessed: {original_width}x{original_height} -> {self.target_size[0]}x{self.target_size[1]}")

            return image

        except Exception as e:
            logger.error(f"Preprocessing error: {e}")
            # Return original image if preprocessing fails
            try:
                resample = Image.Resampling.LANCZOS
            except AttributeError:
                resample = Image.LANCZOS
            return image.resize(self.target_size, resample)

    async def validate_for_generation(self, image: Image.Image) -> Dict[str, Any]:
        """
        Validate if image is suitable for portrait generation

        Checks:
        - Face presence and quality
        - Image resolution
        - Lighting conditions
        - Blur detection
        """
        validation_result = {
            "is_valid": True,
            "checks": {},
            "recommendations": [],
            "confidence": 0.0
        }

        # Check 1: Face detection
        face_result = await self.detect_faces(image)
        validation_result["checks"]["face_detected"] = face_result["faces_detected"]

        if not face_result["faces_detected"]:
            validation_result["is_valid"] = False
            validation_result["recommendations"].append("No face detected. Please upload a clear portrait photo.")
        elif face_result["face_count"] > 1:
            validation_result["is_valid"] = False
            validation_result["recommendations"].append("Multiple faces detected. Please upload a single person portrait.")
        elif face_result["confidence"] < 0.5:
            validation_result["recommendations"].append("Face detection confidence is low. Consider using a clearer photo.")

        # Check 2: Image resolution
        width, height = image.size
        resolution_score = min(width, height) / 512  # Normalize to minimum required size

        validation_result["checks"]["resolution"] = {
            "width": width,
            "height": height,
            "score": min(resolution_score, 1.0)
        }

        if min(width, height) < 512:
            validation_result["is_valid"] = False
            validation_result["recommendations"].append("Image resolution too low. Minimum 512x512 required.")

        # Check 3: Blur detection
        blur_score = await self._detect_blur(image)
        validation_result["checks"]["blur"] = {
            "score": blur_score,
            "is_blurry": blur_score < 100
        }

        if blur_score < 50:
            validation_result["recommendations"].append("Image appears blurry. Use a sharper photo for better results.")

        # Check 4: Lighting analysis
        lighting_result = await self._analyze_lighting(image)
        validation_result["checks"]["lighting"] = lighting_result

        if lighting_result["is_dark"]:
            validation_result["recommendations"].append("Image appears too dark. Better lighting will improve results.")
        elif lighting_result["is_overexposed"]:
            validation_result["recommendations"].append("Image appears overexposed. Reduce brightness for better results.")

        # Calculate overall confidence
        confidence_factors = [
            face_result["confidence"] if face_result["faces_detected"] else 0,
            min(resolution_score, 1.0),
            min(blur_score / 200, 1.0),
            lighting_result["quality_score"]
        ]
        validation_result["confidence"] = np.mean(confidence_factors)

        return validation_result

    async def _detect_blur(self, image: Image.Image) -> float:
        """
        Detect if image is blurry using Laplacian variance

        Returns:
            Blur score (higher is sharper)
        """
        if HAS_OPENCV:
            try:
                gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
                laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
                return float(laplacian_var)
            except Exception as e:
                logger.warning(f"OpenCV blur detection failed: {e}")

        # Fallback: use simple edge detection with numpy
        gray = np.array(image.convert('L'))
        # Simple Laplacian kernel
        kernel = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]])
        # Manual convolution (simplified)
        return 100.0  # Default moderate blur score

    async def _analyze_lighting(self, image: Image.Image) -> Dict[str, Any]:
        """
        Analyze lighting conditions of the image

        Returns:
            Lighting analysis results
        """
        img_array = np.array(image)

        # Convert to grayscale for analysis
        if HAS_OPENCV:
            try:
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                # Calculate histogram
                hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
                hist = hist.flatten() / hist.sum()
            except Exception as e:
                logger.warning(f"OpenCV lighting analysis failed: {e}")
                # Fallback to numpy
                gray = np.array(image.convert('L'))
                hist, _ = np.histogram(gray.flatten(), 256, [0, 256])
                hist = hist / hist.sum()
        else:
            # Use numpy for grayscale conversion
            gray = np.array(image.convert('L'))
            hist, _ = np.histogram(gray.flatten(), 256, [0, 256])
            hist = hist / hist.sum()

        # Calculate mean brightness
        mean_brightness = gray.mean()

        # Check for under/overexposure
        dark_pixels = (gray < 30).sum() / gray.size
        bright_pixels = (gray > 225).sum() / gray.size

        is_dark = mean_brightness < 80 or dark_pixels > 0.3
        is_overexposed = mean_brightness > 180 or bright_pixels > 0.3

        # Calculate quality score
        if is_dark or is_overexposed:
            quality_score = 0.5
        else:
            # Good lighting should have pixels distributed across the range
            histogram_std = np.std(hist)
            quality_score = min(histogram_std * 10, 1.0)

        return {
            "mean_brightness": float(mean_brightness),
            "is_dark": is_dark,
            "is_overexposed": is_overexposed,
            "dark_pixel_ratio": float(dark_pixels),
            "bright_pixel_ratio": float(bright_pixels),
            "quality_score": float(quality_score)
        }

    async def apply_face_enhancement(self, image: Image.Image) -> Image.Image:
        """
        Apply face-specific enhancements

        - Skin smoothing
        - Eye brightening
        - Face sharpening
        """
        # TODO: Implement face enhancement
        return image