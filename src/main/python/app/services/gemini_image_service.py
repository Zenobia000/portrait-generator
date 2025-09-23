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

        # Load Korean-style prompts for each style
        self.style_prompts = self._load_korean_style_prompts()

    def _load_korean_style_prompts(self) -> Dict[str, str]:
        """Load detailed Korean-style prompts for each portrait style"""
        return {
            StyleType.PROFESSIONAL: """
            Transform this portrait into a professional Korean business style:
            - Clean, sophisticated look with subtle Korean beauty standards
            - Soft, natural lighting that enhances facial features
            - Professional attire with modern Korean fashion sensibility
            - Smooth, glass-like skin texture popular in Korean beauty
            - Confident but approachable expression
            - Neutral gradient background (white to light gray)
            - High-quality, studio-like finish
            - Maintain the person's unique facial features while enhancing overall appearance
            - Korean professional photography style with attention to detail
            """,

            StyleType.KOREAN: """
            Create a Korean photo booth (purikura) style portrait:
            - Signature Korean beauty aesthetics with porcelain-like skin
            - Soft, dreamy lighting with a subtle glow effect
            - Pastel color palette (soft pinks, lavenders, sky blues)
            - Gentle facial feature enhancement maintaining natural proportions
            - Sweet, gentle expression with slight smile
            - Soft focus effect around the edges while keeping face sharp
            - Korean idol-inspired styling and makeup look
            - Gradient background in Korean photo booth style (pink to purple or blue)
            - Add subtle sparkle or bokeh effects for magical feel
            - Kawaii/cute aesthetic popular in Korean culture
            """,

            StyleType.CREATIVE: """
            Generate a creative artistic Korean-inspired portrait:
            - Modern Korean art influence with unique color combinations
            - Artistic lighting with creative shadows and highlights
            - Vibrant but harmonious color scheme
            - Stylized approach while maintaining photorealistic quality
            - Contemporary Korean fashion and beauty trends
            - Interesting background with artistic elements or patterns
            - Creative composition with artistic flair
            - Express personality through unique styling choices
            - Professional artistic photography quality
            - Balance between creativity and portrait authenticity
            """,

            StyleType.CASUAL: """
            Create a casual Korean lifestyle portrait:
            - Natural, relaxed Korean beauty style
            - Soft, natural lighting as if taken outdoors or in cozy indoor setting
            - Comfortable, casual Korean fashion
            - Authentic, genuine smile and relaxed expression
            - Natural skin texture with healthy glow
            - Lifestyle setting background (cafe, park, modern room)
            - Warm, friendly atmosphere
            - Perfect for social media and personal branding
            - Korean casual photography aesthetic
            - Approachable and down-to-earth feeling
            """
        }

    async def generate_styled_portrait(
        self,
        image_path: str,
        style: StyleType,
        enhancement_level: float = 0.7,
        custom_prompt: Optional[str] = None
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
            base_prompt = custom_prompt or self.style_prompts.get(style, self.style_prompts[StyleType.KOREAN])

            # Create detailed prompt for IMAGE GENERATION (not analysis)
            detailed_prompt = f"""
            GENERATE A NEW IMAGE based on the uploaded portrait with the following style requirements:

            {base_prompt}

            Enhancement Instructions:
            - Enhancement Level: {enhancement_level * 100}%
            - {"Strong beautification and refinement" if enhancement_level > 0.7 else "Subtle, natural enhancement"}
            - Maintain the person's core facial features and identity
            - Apply Korean beauty standards appropriately
            - Ensure high-quality, professional result
            - Keep the portrait appropriate and tasteful

            Technical Requirements for GENERATED IMAGE:
            - High resolution output (minimum 1024x1024)
            - Professional photography quality
            - Proper color balance and lighting
            - Sharp details where appropriate
            - Smooth gradients and transitions

            IMPORTANT: Please GENERATE a new stylized image, not just describe the image.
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