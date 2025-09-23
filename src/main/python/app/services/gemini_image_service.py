"""
Gemini 2.5 Flash Image (Nano Banana) API service for real style transfer
"""

import os
import base64
import asyncio
from typing import Dict, Any, Optional
from PIL import Image
import io
from datetime import datetime

try:
    from google import genai
    from google.genai import types
    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False

from app.core.config import settings
from app.core.logging import logger
from app.models.schemas import StyleType

class GeminiImageService:
    """Service for AI-powered image generation and style transfer using Gemini 2.5 Flash Image"""

    def __init__(self):
        # Initialize Gemini 2.5 Flash Image API with new SDK
        if HAS_GEMINI and settings.GEMINI_API_KEY:
            try:
                # Use the new Google Gen AI client
                self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
                self.model_name = "gemini-2.5-flash-image-preview"
                logger.info("Gemini 2.5 Flash Image API initialized successfully with new SDK")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini client: {e}")
                self.client = None
        else:
            self.client = None
            if not HAS_GEMINI:
                logger.warning("Gemini API library not installed - running in mock mode")
            else:
                logger.warning("Gemini API key not configured - running in mock mode")

        # Load professional style prompts for each style
        self.style_prompts = self._load_professional_style_prompts()

    def _load_professional_style_prompts(self) -> Dict[str, str]:
        """Load professional image generation prompts using industry-standard terminology"""
        return {
            StyleType.PROFESSIONAL: """
            GENERATE a professional portrait with these technical specifications:

            LIGHTING SETUP:
            - Key light: Soft butterfly lighting with 2:1 ratio
            - Fill light: Subtle shadow detail preservation
            - Color temperature: 5600K (daylight balanced)
            - Light quality: Soft diffused lighting to minimize harsh shadows

            COMPOSITION & FRAMING:
            - Portrait orientation, head and shoulders composition
            - Rule of thirds eye placement
            - Professional headshot crop (upper torso visible)
            - Clean, minimal background with subtle gradient

            IMAGE QUALITY PARAMETERS:
            - Resolution: High definition (minimum 1024x1024)
            - Dynamic range: Full tonal range from shadows to highlights
            - Color depth: Professional color gamut
            - Sharpness: Crisp detail in eyes and facial features
            - Noise level: Minimal, clean image quality

            PROFESSIONAL STYLING:
            - Business appropriate attire
            - Confident, approachable expression
            - Professional grooming and appearance
            - Neutral, timeless aesthetic
            """,

            StyleType.KOREAN: """
            GENERATE a portrait with Korean beauty photography aesthetics:

            LIGHTING CHARACTERISTICS:
            - Soft, even illumination with gentle fill
            - High key lighting setup for luminous skin tones
            - Color temperature: Slightly warm (5000K-5400K)
            - Minimal contrast for glass-like skin texture

            AESTHETIC PARAMETERS:
            - Skin texture: Smooth, porcelain-like finish
            - Color palette: Soft pastels (rose, lavender, pearl tones)
            - Post-processing style: Clean, ethereal look
            - Background: Soft gradient or bokeh effect

            TECHNICAL SPECIFICATIONS:
            - Portrait retouching: Subtle enhancement maintaining natural features
            - Color grading: Pastel color harmony
            - Softness level: Gentle glow effect without over-blur
            - Composition: Center-weighted with breathing room
            """,

            StyleType.CREATIVE: """
            GENERATE an artistic portrait with creative photography techniques:

            CREATIVE LIGHTING:
            - Mixed lighting sources for dynamic shadows
            - Creative color temperature combinations
            - Dramatic light-to-shadow ratios for mood
            - Artistic use of practical lights or colored gels

            ARTISTIC PARAMETERS:
            - Creative composition beyond traditional rules
            - Unique perspective or angle
            - Artistic color grading with mood-specific palette
            - Background integration with artistic elements

            POST-PROCESSING STYLE:
            - Contemporary digital art influences
            - Selective color enhancement
            - Creative depth of field effects
            - Professional artistic finish
            """,

            StyleType.CASUAL: """
            GENERATE a natural lifestyle portrait:

            NATURAL LIGHTING:
            - Soft, natural light sources (window light, outdoor shade)
            - Warm color temperature (3200K-4800K)
            - Even, flattering illumination
            - Minimal artificial lighting artifacts

            LIFESTYLE AESTHETIC:
            - Relaxed, authentic expression
            - Natural skin texture with healthy glow
            - Casual, contemporary styling
            - Environmental context (indoor/outdoor lifestyle setting)

            IMAGE PROCESSING:
            - Minimal retouching for natural look
            - Warm, inviting color grading
            - Authentic color reproduction
            - Comfortable, approachable mood
            """
        }

    def _generate_adjustment_prompt(self, adjustments: Dict[str, Any]) -> str:
        """Generate professional adjustment prompt from UI parameters"""
        prompt_parts = []

        # 光線調整轉換為專業術語
        if adjustments.get('exposure', 0) != 0:
            exposure = adjustments['exposure']
            if exposure > 0:
                prompt_parts.append(f"Increase exposure compensation by +{exposure/20:.1f} stops")
            else:
                prompt_parts.append(f"Decrease exposure compensation by {abs(exposure)/20:.1f} stops")

        if adjustments.get('highlights', 0) != 0:
            highlights = adjustments['highlights']
            if highlights > 0:
                prompt_parts.append(f"Enhance highlight detail preservation by {highlights}%")
            else:
                prompt_parts.append(f"Increase highlight recovery by {abs(highlights)}%")

        if adjustments.get('shadows', 0) != 0:
            shadows = adjustments['shadows']
            if shadows > 0:
                prompt_parts.append(f"Lift shadow detail by {shadows}%")
            else:
                prompt_parts.append(f"Deepen shadow contrast by {abs(shadows)}%")

        if adjustments.get('contrast', 0) != 0:
            contrast = adjustments['contrast']
            if contrast > 0:
                prompt_parts.append(f"Increase dynamic range contrast by {contrast}%")
            else:
                prompt_parts.append(f"Reduce tonal contrast by {abs(contrast)}%")

        # 色彩調整轉換為色彩科學術語
        if adjustments.get('saturation', 0) != 0:
            saturation = adjustments['saturation']
            if saturation > 0:
                prompt_parts.append(f"Increase chromatic saturation by {saturation}%")
            else:
                prompt_parts.append(f"Reduce color intensity by {abs(saturation)}%")

        if adjustments.get('warmth', 0) != 0:
            warmth = adjustments['warmth']
            if warmth > 0:
                prompt_parts.append(f"Shift color temperature warmer by {warmth*10}K")
            else:
                prompt_parts.append(f"Shift color temperature cooler by {abs(warmth)*10}K")

        # 圖像細節調整
        if adjustments.get('sharpness', 0) != 0:
            sharpness = adjustments['sharpness']
            if sharpness > 0:
                prompt_parts.append(f"Apply edge sharpening enhancement {sharpness}%")
            else:
                prompt_parts.append(f"Apply subtle softening {abs(sharpness)}%")

        if adjustments.get('vignette', 0) != 0:
            vignette = adjustments['vignette']
            if vignette > 0:
                prompt_parts.append(f"Add subtle vignette effect {vignette}%")
            else:
                prompt_parts.append(f"Remove vignetting artifacts {abs(vignette)}%")

        if prompt_parts:
            return "PROFESSIONAL ADJUSTMENTS:\n" + "\n".join(f"- {part}" for part in prompt_parts)
        return ""

    async def generate_styled_portrait(
        self,
        image_path: str,
        style: StyleType,
        enhancement_level: float = 0.7,
        custom_prompt: Optional[str] = None,
        ai_adjustments: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a styled portrait using Gemini 2.5 Flash Image API

        Args:
            image_path: Path to the input image
            style: Portrait style to apply
            enhancement_level: Enhancement strength (0-1)
            custom_prompt: Optional custom prompt to override default

        Returns:
            Dictionary containing generation results
        """

        start_time = datetime.now()

        try:
            # Load and prepare image
            image = Image.open(image_path)

            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')

            logger.info(f"Generating Korean-style portrait - Style: {style}, Enhancement: {enhancement_level}")

            # Get style-specific prompt
            base_prompt = custom_prompt or self.style_prompts.get(style, self.style_prompts[StyleType.PROFESSIONAL])

            # Generate adjustment-specific prompt if AI adjustments provided
            adjustment_prompt = ""
            if ai_adjustments:
                adjustment_prompt = self._generate_adjustment_prompt(ai_adjustments)

            # Create detailed prompt for IMAGE GENERATION using professional terminology
            detailed_prompt = f"""
            GENERATE A NEW PORTRAIT IMAGE based on the uploaded photograph with these specifications:

            BASE STYLE REQUIREMENTS:
            {base_prompt}

            {adjustment_prompt}

            ENHANCEMENT PARAMETERS:
            - Enhancement intensity: {enhancement_level * 100}%
            - Enhancement approach: {"Advanced portrait optimization" if enhancement_level > 0.7 else "Subtle natural enhancement"}
            - Facial feature preservation: Maintain subject's unique characteristics and identity
            - Skin texture processing: Professional portrait retouching standards
            - Quality standards: Commercial photography level output

            TECHNICAL IMAGE SPECIFICATIONS:
            - Output resolution: Minimum 1024x1024 pixels
            - Image quality: Professional photography standards
            - Color space: sRGB with proper color management
            - Bit depth: High quality color reproduction
            - Compression: Minimal quality loss
            - Metadata preservation: Professional image standards

            GENERATION REQUIREMENTS:
            - OUTPUT: Generate a new processed portrait image
            - PRESERVE: Original subject identity and core facial features
            - ENHANCE: Professional portrait photography quality
            - APPLY: Specified style and adjustments accurately
            - MAINTAIN: Appropriate and professional appearance

            CRITICAL: This is an IMAGE GENERATION request. Please produce a new stylized portrait image, not image analysis or description.
            """

            if self.client:
                # Actual Gemini 2.5 Flash Image API call using new SDK
                try:
                    # Use the new SDK's chat interface for image generation
                    # Create chat for image generation (supports image input and output)
                    chat = self.client.chats.create(model=self.model_name)

                    # Send image and prompt to generate styled portrait
                    response = await asyncio.to_thread(
                        chat.send_message,
                        [detailed_prompt, image]  # PIL Image can be passed directly
                    )

                    # Debug: Log response structure
                    logger.info(f"Gemini API response type: {type(response)}")
                    logger.info(f"Response candidates: {len(response.candidates) if hasattr(response, 'candidates') else 0}")

                    # Extract generated image and text from response
                    image_found = False
                    generated_image_data = None
                    response_text = ""

                    if hasattr(response, 'candidates') and response.candidates:
                        candidate = response.candidates[0]
                        if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                            for i, part in enumerate(response.candidates[0].content.parts):
                                if hasattr(part, 'text') and part.text:
                                    response_text = part.text
                                    logger.info(f"Got response text: {part.text[:100]}...")
                                elif hasattr(part, 'inline_data') and part.inline_data:
                                    # Found generated image data
                                    try:
                                        # Try different ways to access the image data
                                        if hasattr(part.inline_data, 'data'):
                                            generated_image_data = part.inline_data.data
                                        elif hasattr(part.inline_data, 'image_bytes'):
                                            generated_image_data = part.inline_data.image_bytes
                                        else:
                                            # Log the structure to debug
                                            logger.info(f"inline_data structure: {dir(part.inline_data)}")
                                            generated_image_data = part.inline_data

                                        image_found = True
                                        logger.info(f"Found generated image data in part {i}, type: {type(generated_image_data)}")
                                    except Exception as e:
                                        logger.error(f"Error accessing inline_data: {e}")
                                        logger.info(f"inline_data type: {type(part.inline_data)}")
                                        logger.info(f"inline_data attributes: {dir(part.inline_data)}")

                    if image_found:
                        result = {
                            "success": True,
                            "style_applied": style.value,
                            "enhancement_level": enhancement_level,
                            "generated_image_data": generated_image_data,
                            "description": response_text or "Korean-style portrait generated successfully",
                            "mock_mode": False
                        }
                    else:
                        # No image generated, but we got a text response
                        if response_text:
                            logger.warning("Gemini 2.5 Flash Image returned text only, no image generated")
                            result = {
                                "success": True,  # Mark as success for analysis mode
                                "style_applied": style.value,
                                "enhancement_level": enhancement_level,
                                "generated_image_data": None,
                                "description": f"AI analysis: {response_text[:200]}...",
                                "mock_mode": True,
                                "ai_description": response_text
                            }
                        else:
                            result = {
                                "success": False,
                                "error": "No image data or text found in Gemini API response",
                                "style_applied": style.value,
                                "description": "Generation failed - empty response"
                            }

                except Exception as api_error:
                    logger.error(f"Gemini API error: {api_error}")
                    result = {
                        "success": False,
                        "error": f"API Error: {str(api_error)}",
                        "style_applied": style.value
                    }

            else:
                # Mock mode for development
                await asyncio.sleep(3)  # Simulate API processing time
                result = {
                    "success": True,
                    "description": f"Mock Korean-style generation for {style.value} style",
                    "style_applied": style.value,
                    "enhancement_level": enhancement_level,
                    "mock_mode": True,
                    "generated_image_data": None  # No actual image in mock mode
                }

            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            result["processing_time"] = processing_time

            if result["success"]:
                logger.success(f"Korean portrait generation completed in {processing_time:.2f}s")
            else:
                logger.error(f"Korean portrait generation failed: {result.get('error', 'Unknown error')}")

            return result

        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "style_applied": style.value
            }

    async def save_generated_image(
        self,
        image_data: bytes,
        output_path: str
    ) -> bool:
        """
        Save generated image data to file

        Args:
            image_data: Binary image data from Gemini API
            output_path: Path to save the image

        Returns:
            True if successful, False otherwise
        """
        try:
            if image_data is None:
                logger.warning("No image data provided to save")
                return False

            # Decode base64 if necessary
            if isinstance(image_data, str):
                image_data = base64.b64decode(image_data)

            # Load and save image
            image = Image.open(io.BytesIO(image_data))

            # Ensure output directory exists
            output_dir = os.path.dirname(output_path)
            os.makedirs(output_dir, exist_ok=True)

            image.save(output_path, quality=95)

            logger.info(f"Generated image saved to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to save generated image: {e}")
            return False

    def validate_api_key(self) -> bool:
        """Validate if Gemini API key is properly configured"""
        return bool(HAS_GEMINI and settings.GEMINI_API_KEY and self.client)

    async def get_generation_quota(self) -> Dict[str, Any]:
        """Get API usage quota information"""
        # This would require additional API calls to check quotas
        # For now, return basic info
        return {
            "api_available": self.validate_api_key(),
            "model": "gemini-2.5-flash-image-preview" if self.validate_api_key() else "mock",
            "features": [
                "Korean-style beauty enhancement",
                "Professional portrait generation",
                "Style transfer",
                "High-quality output"
            ]
        }