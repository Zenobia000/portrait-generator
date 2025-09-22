"""
Pydantic models for API request/response
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any, Literal, Tuple
from datetime import datetime
from enum import Enum

# Enums
class StyleType(str, Enum):
    """Available portrait styles"""
    PROFESSIONAL = "professional"
    KOREAN = "korean"
    CREATIVE = "creative"
    CASUAL = "casual"

class GenerationStatus(str, Enum):
    """Generation task status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

# Image Models
class ImageInfo(BaseModel):
    """Image information model"""
    id: str
    hash: str
    filename: str
    size: int
    dimensions: Tuple[int, int]
    format: str
    uploaded_at: datetime
    user_id: Optional[str] = None
    face_detected: bool = False
    face_count: int = 0
    face_confidence: float = 0.0

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class ImageUploadResponse(BaseModel):
    """Response for image upload"""
    success: bool
    message: str
    image_id: str
    image_info: ImageInfo

# Generation Models
class GenerationRequest(BaseModel):
    """Portrait generation request"""
    image_id: str = Field(..., description="ID of uploaded image")
    style: StyleType = Field(StyleType.PROFESSIONAL, description="Portrait style")
    enhancement_level: float = Field(
        0.7,
        ge=0.0,
        le=1.0,
        description="Enhancement level (0-1)"
    )
    background: Optional[str] = Field(None, description="Background preference")
    custom_prompt: Optional[str] = Field(None, max_length=500, description="Custom generation prompt")

    @validator("custom_prompt")
    def validate_prompt(cls, v):
        """Validate custom prompt for safety"""
        if v:
            # Basic content filtering
            blocked_words = ["nude", "nsfw", "explicit", "adult"]
            if any(word in v.lower() for word in blocked_words):
                raise ValueError("Inappropriate content detected in prompt")
        return v

class GenerationResponse(BaseModel):
    """Response for generation request"""
    task_id: str
    status: GenerationStatus
    message: str
    estimated_time: int = Field(..., description="Estimated time in seconds")
    created_at: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class GenerationResult(BaseModel):
    """Generation task result"""
    task_id: str
    status: GenerationStatus
    progress: int = Field(0, ge=0, le=100)
    stage: Optional[str] = None
    result_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_time: Optional[float] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

# Style Models
class StyleInfo(BaseModel):
    """Style information"""
    id: str
    name: str
    description: str
    preview_url: str
    emoji: str
    prompt_template: str
    is_premium: bool = False
    order: int = 0
    example_images: List[str] = []

class StyleListResponse(BaseModel):
    """Response for style list"""
    styles: List[StyleInfo]
    total: int

# User Models (for future use)
class UserCreate(BaseModel):
    """User registration model"""
    email: str = Field(..., pattern="^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    """User login model"""
    email: str
    password: str

class UserProfile(BaseModel):
    """User profile information"""
    id: str
    email: str
    name: str
    created_at: datetime
    generation_count: int = 0
    is_premium: bool = False
    remaining_quota: int = 5

# Analytics Models
class GenerationStats(BaseModel):
    """Generation statistics"""
    total_generations: int
    successful_generations: int
    failed_generations: int
    average_processing_time: float
    popular_styles: Dict[str, int]
    peak_hour: int
    daily_average: float

class SystemMetrics(BaseModel):
    """System performance metrics"""
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    api_latency_ms: float
    concurrent_generations: int
    queue_size: int
    cache_hit_rate: float

# Error Models
class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: str
    code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

# Validation Models
class ImageValidationResult(BaseModel):
    """Image validation result"""
    valid: bool
    checks: Dict[str, Any]
    recommendations: List[str]
    confidence: float

# Batch Processing Models
class BatchGenerationRequest(BaseModel):
    """Batch generation request"""
    image_ids: List[str] = Field(..., min_items=1, max_items=10)
    style: StyleType
    enhancement_level: float = Field(0.7, ge=0.0, le=1.0)
    priority: Literal["normal", "high"] = "normal"

class BatchGenerationResponse(BaseModel):
    """Batch generation response"""
    batch_id: str
    task_ids: List[str]
    total_images: int
    estimated_time: int
    status: GenerationStatus

# Webhook Models
class WebhookConfig(BaseModel):
    """Webhook configuration"""
    url: str = Field(..., pattern="^https?://")
    events: List[str] = Field(..., min_items=1)
    secret: Optional[str] = None
    active: bool = True

class WebhookPayload(BaseModel):
    """Webhook event payload"""
    event: str
    task_id: str
    timestamp: datetime
    data: Dict[str, Any]