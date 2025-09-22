"""
Style management endpoints
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any
from app.models.schemas import StyleInfo, StyleListResponse
from app.core.logging import logger

router = APIRouter(prefix="/styles")

# Predefined styles for MVP
AVAILABLE_STYLES = [
    StyleInfo(
        id="professional",
        name="商務專業",
        description="適合 LinkedIn、履歷、公司官網的正式形象照",
        preview_url="/assets/styles/professional.jpg",
        emoji="💼",
        prompt_template="""
        Transform this photo into a professional business portrait:
        - Formal attire appearance
        - Confident and approachable expression
        - Clean, neutral office or gradient background
        - Professional studio lighting
        - High-quality, sharp details
        - Corporate headshot style
        Keep the person's facial features and identity intact.
        """,
        is_premium=False,
        order=1,
        example_images=[
            "/examples/professional_1.jpg",
            "/examples/professional_2.jpg",
            "/examples/professional_3.jpg"
        ]
    ),
    StyleInfo(
        id="korean",
        name="韓式證件",
        description="清新自然的韓國證件照風格，美肌效果出眾",
        preview_url="/assets/styles/korean.jpg",
        emoji="🌸",
        prompt_template="""
        Create a Korean-style ID photo portrait:
        - Soft, glowing skin with K-beauty aesthetic
        - Natural but enhanced beauty
        - Pastel color tones (pink/blue gradient background)
        - Soft focus effect while maintaining clarity
        - Sweet and natural expression
        - Light makeup effect
        - Dreamy atmosphere
        Maintain recognizable facial features with subtle beautification.
        """,
        is_premium=False,
        order=2,
        example_images=[
            "/examples/korean_1.jpg",
            "/examples/korean_2.jpg",
            "/examples/korean_3.jpg"
        ]
    ),
    StyleInfo(
        id="creative",
        name="創意活潑",
        description="展現個性的創意形象照，色彩豐富有藝術感",
        preview_url="/assets/styles/creative.jpg",
        emoji="🎨",
        prompt_template="""
        Generate a creative professional portrait:
        - Artistic and vibrant style
        - Unique lighting or color effects
        - Modern and innovative feel
        - Express personality and creativity
        - Interesting but not distracting background
        - Bold but professional appearance
        Keep it professional while showcasing individuality.
        """,
        is_premium=True,
        order=3,
        example_images=[
            "/examples/creative_1.jpg",
            "/examples/creative_2.jpg",
            "/examples/creative_3.jpg"
        ]
    ),
    StyleInfo(
        id="casual",
        name="休閒日常",
        description="輕鬆自然的日常形象，親和力十足",
        preview_url="/assets/styles/casual.jpg",
        emoji="☕",
        prompt_template="""
        Create a casual professional portrait:
        - Relaxed and approachable appearance
        - Smart casual attire
        - Natural lighting
        - Lifestyle setting (cafe, modern workspace, outdoor)
        - Genuine smile and expression
        - Comfortable and authentic feel
        Perfect for social media and personal branding.
        """,
        is_premium=False,
        order=4,
        example_images=[
            "/examples/casual_1.jpg",
            "/examples/casual_2.jpg",
            "/examples/casual_3.jpg"
        ]
    )
]

@router.get("/", response_model=StyleListResponse)
async def get_all_styles(
    include_premium: bool = True
) -> StyleListResponse:
    """
    Get all available portrait styles

    - include_premium: Whether to include premium styles
    """

    styles = AVAILABLE_STYLES

    if not include_premium:
        styles = [s for s in styles if not s.is_premium]

    # Sort by order
    styles = sorted(styles, key=lambda x: x.order)

    logger.info(f"Returning {len(styles)} styles (include_premium={include_premium})")

    return StyleListResponse(
        styles=styles,
        total=len(styles)
    )

@router.get("/{style_id}", response_model=StyleInfo)
async def get_style(style_id: str) -> StyleInfo:
    """
    Get details of a specific style

    Returns complete style information including prompt template
    """

    style = next((s for s in AVAILABLE_STYLES if s.id == style_id), None)

    if not style:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Style '{style_id}' not found"
        )

    return style

@router.get("/{style_id}/examples")
async def get_style_examples(
    style_id: str,
    limit: int = 6
) -> Dict[str, Any]:
    """
    Get example images for a specific style

    Returns before/after comparisons
    """

    style = next((s for s in AVAILABLE_STYLES if s.id == style_id), None)

    if not style:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Style '{style_id}' not found"
        )

    # Generate example data (in production, fetch from storage)
    examples = []
    for i in range(min(limit, len(style.example_images))):
        examples.append({
            "id": f"example_{style_id}_{i+1}",
            "style": style_id,
            "before_url": f"/examples/{style_id}/before_{i+1}.jpg",
            "after_url": f"/examples/{style_id}/after_{i+1}.jpg",
            "description": f"Example {i+1} - {style.name}"
        })

    return {
        "style_id": style_id,
        "style_name": style.name,
        "total_examples": len(examples),
        "examples": examples
    }

@router.get("/{style_id}/prompt")
async def get_style_prompt(style_id: str) -> Dict[str, str]:
    """
    Get the prompt template for a style

    Useful for debugging and customization
    """

    style = next((s for s in AVAILABLE_STYLES if s.id == style_id), None)

    if not style:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Style '{style_id}' not found"
        )

    return {
        "style_id": style_id,
        "style_name": style.name,
        "prompt_template": style.prompt_template,
        "is_premium": style.is_premium
    }

@router.post("/{style_id}/popularity")
async def increment_style_popularity(style_id: str) -> Dict[str, Any]:
    """
    Track style usage for analytics

    Called when a user selects a style for generation
    """

    style = next((s for s in AVAILABLE_STYLES if s.id == style_id), None)

    if not style:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Style '{style_id}' not found"
        )

    # TODO: Implement actual tracking in database/analytics
    logger.info(f"Style usage tracked: {style_id}")

    return {
        "success": True,
        "style_id": style_id,
        "message": "Style usage recorded"
    }

@router.get("/featured/today")
async def get_featured_styles() -> List[StyleInfo]:
    """
    Get today's featured styles

    Returns a curated list of styles to promote
    """

    # For MVP, return Korean and Professional styles as featured
    featured_ids = ["korean", "professional"]
    featured = [s for s in AVAILABLE_STYLES if s.id in featured_ids]

    return featured