"""
Intent Parser Service - Chain of Responsibility Pattern
Extracts design parameters from natural language using LLM
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json
from anthropic import Anthropic
from loguru import logger

from app.core.config import settings
from app.schemas.models import (
    ParsedIntent, CameraAngle, CameraDistance, 
    LightingType, LightingDirection, ArtisticStyle
)


class IntentExtractor(ABC):
    """Base class for intent extraction - Chain of Responsibility"""
    
    def __init__(self):
        self._next_extractor: Optional['IntentExtractor'] = None
    
    def set_next(self, extractor: 'IntentExtractor') -> 'IntentExtractor':
        """Set the next extractor in the chain"""
        self._next_extractor = extractor
        return extractor
    
    @abstractmethod
    def extract(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract specific parameters from text"""
        pass
    
    def handle(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle the extraction and pass to next in chain"""
        result = self.extract(text, context)
        
        if self._next_extractor:
            next_result = self._next_extractor.handle(text, context)
            result.update(next_result)
        
        return result


class SubjectExtractor(IntentExtractor):
    """Extract main subject from prompt"""
    
    def extract(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.debug(f"Extracting subject from: {text[:100]}...")
        
        # Simple keyword extraction (can be enhanced with NER)
        subject = text.strip()
        
        # Remove common prefixes
        prefixes = ["create", "generate", "make", "design", "show me"]
        for prefix in prefixes:
            if subject.lower().startswith(prefix):
                subject = subject[len(prefix):].strip()
        
        return {"subject": subject}


class CameraExtractor(IntentExtractor):
    """Extract camera parameters"""
    
    ANGLE_KEYWORDS = {
        "top-down": ["top down", "top-down", "overhead", "bird's eye", "from above"],
        "eye-level": ["eye level", "eye-level", "straight on", "frontal"],
        "low-angle": ["low angle", "low-angle", "from below", "looking up"],
        "high-angle": ["high angle", "high-angle", "from above"],
        "aerial": ["aerial", "drone", "sky view"],
        "dutch-angle": ["dutch angle", "tilted", "diagonal"]
    }
    
    DISTANCE_KEYWORDS = {
        "close-up": ["close up", "close-up", "closeup", "tight", "macro"],
        "medium": ["medium", "mid shot", "waist up"],
        "wide": ["wide", "full shot", "far", "distant"],
        "extreme-close-up": ["extreme close", "very close"]
    }
    
    def extract(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        text_lower = text.lower()
        result = {}
        
        # Extract angle
        for angle, keywords in self.ANGLE_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                result["camera_angle"] = angle
                logger.debug(f"Detected camera angle: {angle}")
                break
        
        # Extract distance
        for distance, keywords in self.DISTANCE_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                result["camera_distance"] = distance
                logger.debug(f"Detected camera distance: {distance}")
                break
        
        return result


class LightingExtractor(IntentExtractor):
    """Extract lighting parameters"""
    
    TYPE_KEYWORDS = {
        "warm": ["warm", "golden", "cozy", "sunset"],
        "cool": ["cool", "cold", "blue", "icy"],
        "dramatic": ["dramatic", "moody", "contrasty", "intense"],
        "soft": ["soft", "diffused", "gentle", "subtle"],
        "natural": ["natural", "daylight", "ambient"],
        "studio": ["studio", "professional", "even"],
        "golden-hour": ["golden hour", "magic hour", "sunrise", "sunset"]
    }
    
    DIRECTION_KEYWORDS = {
        "front": ["front lit", "front", "forward"],
        "side": ["side lit", "side", "lateral"],
        "back": ["back lit", "backlit", "rim"],
        "top": ["top lit", "overhead", "from above"],
        "bottom": ["bottom lit", "from below"]
    }
    
    def extract(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        text_lower = text.lower()
        result = {}
        
        # Extract type
        for light_type, keywords in self.TYPE_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                result["lighting_type"] = light_type
                logger.debug(f"Detected lighting type: {light_type}")
                break
        
        # Extract direction
        for direction, keywords in self.DIRECTION_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                result["lighting_direction"] = direction
                logger.debug(f"Detected lighting direction: {direction}")
                break
        
        return result


class StyleExtractor(IntentExtractor):
    """Extract artistic style"""
    
    STYLE_KEYWORDS = {
        "photorealistic": ["photorealistic", "realistic", "photo", "lifelike"],
        "illustration": ["illustration", "illustrated", "drawn", "graphic"],
        "3d-render": ["3d render", "3d", "cgi", "rendered"],
        "watercolor": ["watercolor", "watercolour", "painted"],
        "oil-painting": ["oil painting", "oil paint", "classical"],
        "sketch": ["sketch", "pencil", "draft"],
        "anime": ["anime", "manga", "japanese animation"]
    }
    
    def extract(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        text_lower = text.lower()
        
        for style, keywords in self.STYLE_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                logger.debug(f"Detected style: {style}")
                return {"style": style}
        
        return {}


class IntentParserService:
    """
    Main Intent Parser Service
    Uses Chain of Responsibility to extract parameters
    """
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.client = Anthropic(api_key=settings.anthropic_api_key) if use_llm else None
        
        # Build the extraction chain
        self.chain = self._build_chain()
        
        logger.info("IntentParserService initialized")
    
    def _build_chain(self) -> IntentExtractor:
        """Build the chain of extractors"""
        subject = SubjectExtractor()
        camera = CameraExtractor()
        lighting = LightingExtractor()
        style = StyleExtractor()
        
        subject.set_next(camera).set_next(lighting).set_next(style)
        
        return subject
    
    async def parse(self, prompt: str, use_llm_enhancement: bool = True) -> ParsedIntent:
        """
        Parse natural language prompt into structured intent
        
        Args:
            prompt: User's natural language request
            use_llm_enhancement: Whether to use LLM for better extraction
        
        Returns:
            ParsedIntent with extracted parameters
        """
        logger.info(f"Parsing intent from prompt: {prompt[:100]}...")
        
        # Rule-based extraction
        context = {}
        extracted = self.chain.handle(prompt, context)
        
        # LLM enhancement for better accuracy
        if use_llm_enhancement and self.client:
            try:
                llm_extracted = await self._llm_parse(prompt)
                # Merge results, preferring LLM extraction
                extracted.update(llm_extracted)
            except Exception as e:
                logger.warning(f"LLM enhancement failed, using rule-based only: {e}")
        
        # Build ParsedIntent
        intent = ParsedIntent(
            subject=extracted.get("subject", prompt),
            camera_angle=extracted.get("camera_angle"),
            camera_distance=extracted.get("camera_distance"),
            lighting_type=extracted.get("lighting_type"),
            lighting_direction=extracted.get("lighting_direction"),
            style=extracted.get("style"),
            mood=extracted.get("mood"),
            color_palette=extracted.get("color_palette"),
            additional_details=extracted.get("additional_details"),
            confidence=extracted.get("confidence", 0.8)
        )
        
        logger.info(f"Intent parsed successfully: {intent.model_dump_json()}")
        return intent
    
    async def _llm_parse(self, prompt: str) -> Dict[str, Any]:
        """Use LLM for enhanced parameter extraction"""
        
        system_prompt = """You are an expert at analyzing design requests and extracting structured parameters.
Analyze the user's prompt and extract the following parameters in JSON format:

{
  "subject": "main subject of the image",
  "camera_angle": "top-down | eye-level | low-angle | high-angle | aerial | dutch-angle",
  "camera_distance": "close-up | medium | wide | extreme-close-up",
  "lighting_type": "warm | cool | dramatic | soft | natural | studio | golden-hour",
  "lighting_direction": "front | side | back | top | bottom",
  "style": "photorealistic | illustration | 3d-render | watercolor | oil-painting | sketch | anime",
  "mood": "describe the overall mood",
  "color_palette": {"primary": "#hex", "secondary": "#hex"},
  "additional_details": "any other relevant details"
}

Only include fields that are clearly specified or strongly implied. Return valid JSON only."""

        try:
            message = self.client.messages.create(
                model=settings.llm_model,
                max_tokens=1024,
                temperature=0.3,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response_text = message.content[0].text
            
            # Extract JSON from response
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            parsed = json.loads(response_text.strip())
            
            logger.debug(f"LLM parsed intent: {parsed}")
            return parsed
            
        except Exception as e:
            logger.error(f"LLM parsing error: {e}")
            raise
