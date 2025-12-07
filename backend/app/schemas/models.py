"""
Pydantic models for request/response validation
"""
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, HttpUrl
from uuid import UUID, uuid4


# Enums
class CameraAngle(str, Enum):
    TOP_DOWN = "top-down"
    EYE_LEVEL = "eye-level"
    LOW_ANGLE = "low-angle"
    HIGH_ANGLE = "high-angle"
    AERIAL = "aerial"
    DUTCH_ANGLE = "dutch-angle"


class CameraDistance(str, Enum):
    CLOSE_UP = "close-up"
    MEDIUM = "medium"
    WIDE = "wide"
    EXTREME_CLOSE_UP = "extreme-close-up"


class LightingType(str, Enum):
    WARM = "warm"
    COOL = "cool"
    DRAMATIC = "dramatic"
    SOFT = "soft"
    NATURAL = "natural"
    STUDIO = "studio"
    GOLDEN_HOUR = "golden-hour"


class LightingDirection(str, Enum):
    FRONT = "front"
    SIDE = "side"
    BACK = "back"
    TOP = "top"
    BOTTOM = "bottom"


class ArtisticStyle(str, Enum):
    PHOTOREALISTIC = "photorealistic"
    ILLUSTRATION = "illustration"
    RENDER_3D = "3d-render"
    WATERCOLOR = "watercolor"
    OIL_PAINTING = "oil-painting"
    SKETCH = "sketch"
    ANIME = "anime"


class GenerationStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


# Request Models
class GenerateRequest(BaseModel):
    """Request to generate an image from natural language"""
    prompt: str = Field(..., min_length=10, max_length=2000, description="Natural language design request")
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Create a product showcase with warm lighting and top-down view of a luxury watch"
            }
        }


class RefineRequest(BaseModel):
    """Request to refine an existing generation"""
    session_id: UUID = Field(..., description="Session ID from previous generation")
    feedback: str = Field(..., min_length=5, max_length=1000, description="Feedback for refinement")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "123e4567-e89b-12d3-a456-426614174000",
                "feedback": "Make it brighter and closer view"
            }
        }


# Workflow Models
class CameraControl(BaseModel):
    """Camera control parameters"""
    angle: Optional[CameraAngle] = CameraAngle.EYE_LEVEL
    distance: Optional[CameraDistance] = CameraDistance.MEDIUM


class Lighting(BaseModel):
    """Lighting parameters"""
    type: Optional[LightingType] = LightingType.NATURAL
    direction: Optional[LightingDirection] = LightingDirection.FRONT
    intensity: float = Field(default=0.7, ge=0.0, le=1.0)


class ColorPalette(BaseModel):
    """Color palette specification"""
    primary: Optional[str] = None  # Hex color
    secondary: Optional[str] = None
    mood: Optional[str] = "balanced"  # vibrant, muted, monochrome


class Style(BaseModel):
    """Artistic style parameters"""
    artistic_style: Optional[ArtisticStyle] = ArtisticStyle.PHOTOREALISTIC
    mood: Optional[str] = "professional"


class WorkflowParameters(BaseModel):
    """Complete workflow parameters"""
    prompt: str
    camera_control: CameraControl = Field(default_factory=CameraControl)
    lighting: Lighting = Field(default_factory=Lighting)
    color_palette: ColorPalette = Field(default_factory=ColorPalette)
    style: Style = Field(default_factory=Style)
    negative_prompt: Optional[str] = None
    seed: Optional[int] = None


class WorkflowMetadata(BaseModel):
    """Workflow metadata"""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_intent: str
    iteration_number: int = 1


class Workflow(BaseModel):
    """Complete workflow specification"""
    workflow_id: UUID = Field(default_factory=uuid4)
    version: str = "1.0"
    metadata: WorkflowMetadata
    parameters: WorkflowParameters


# Response Models
class GenerationResult(BaseModel):
    """Result of image generation"""
    session_id: UUID
    status: GenerationStatus
    image_url: Optional[HttpUrl] = None
    workflow: Optional[Workflow] = None
    iteration_number: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None


class WorkflowResponse(BaseModel):
    """Workflow details response"""
    workflow: Workflow
    iterations: List[Dict[str, Any]] = []
    total_iterations: int = 0


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Internal Models
class ParsedIntent(BaseModel):
    """Parsed intent from natural language"""
    subject: str
    camera_angle: Optional[CameraAngle] = None
    camera_distance: Optional[CameraDistance] = None
    lighting_type: Optional[LightingType] = None
    lighting_direction: Optional[LightingDirection] = None
    color_palette: Optional[Dict[str, str]] = None
    style: Optional[ArtisticStyle] = None
    mood: Optional[str] = None
    additional_details: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class FeedbackAnalysis(BaseModel):
    """Analysis of user feedback"""
    sentiment: str  # positive, negative, neutral
    requested_changes: Dict[str, Any]
    priority_areas: List[str]
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
