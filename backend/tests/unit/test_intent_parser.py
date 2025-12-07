"""
Test suite for Intent Parser Service
"""
import pytest
from app.services.intent_parser.parser import (
    IntentParserService,
    SubjectExtractor,
    CameraExtractor,
    LightingExtractor,
    StyleExtractor
)


@pytest.fixture
def parser():
    """Create parser instance for testing"""
    return IntentParserService(use_llm=False)


class TestSubjectExtractor:
    """Test subject extraction"""
    
    def test_extract_simple_subject(self):
        extractor = SubjectExtractor()
        result = extractor.extract("create a red sports car", {})
        assert "subject" in result
        assert "red sports car" in result["subject"].lower()
    
    def test_extract_with_prefix(self):
        extractor = SubjectExtractor()
        result = extractor.extract("generate a beautiful sunset", {})
        assert "beautiful sunset" in result["subject"].lower()


class TestCameraExtractor:
    """Test camera parameter extraction"""
    
    def test_extract_top_down_angle(self):
        extractor = CameraExtractor()
        result = extractor.extract("top-down view of a watch", {})
        assert result.get("camera_angle") == "top-down"
    
    def test_extract_close_up_distance(self):
        extractor = CameraExtractor()
        result = extractor.extract("close-up shot of a flower", {})
        assert result.get("camera_distance") == "close-up"
    
    def test_no_camera_params(self):
        extractor = CameraExtractor()
        result = extractor.extract("a beautiful landscape", {})
        assert len(result) == 0


class TestLightingExtractor:
    """Test lighting parameter extraction"""
    
    def test_extract_warm_lighting(self):
        extractor = LightingExtractor()
        result = extractor.extract("warm lighting on a cozy room", {})
        assert result.get("lighting_type") == "warm"
    
    def test_extract_dramatic_lighting(self):
        extractor = LightingExtractor()
        result = extractor.extract("dramatic moody lighting", {})
        assert result.get("lighting_type") == "dramatic"
    
    def test_extract_side_lighting(self):
        extractor = LightingExtractor()
        result = extractor.extract("side lit portrait", {})
        assert result.get("lighting_direction") == "side"


class TestStyleExtractor:
    """Test style extraction"""
    
    def test_extract_photorealistic(self):
        extractor = StyleExtractor()
        result = extractor.extract("photorealistic render", {})
        assert result.get("style") == "photorealistic"
    
    def test_extract_illustration(self):
        extractor = StyleExtractor()
        result = extractor.extract("illustrated children's book style", {})
        assert result.get("style") == "illustration"


@pytest.mark.asyncio
class TestIntentParser:
    """Test complete intent parsing"""
    
    async def test_parse_simple_prompt(self, parser):
        prompt = "Create a product showcase"
        intent = await parser.parse(prompt, use_llm_enhancement=False)
        
        assert intent.subject is not None
        assert intent.confidence > 0
    
    async def test_parse_complex_prompt(self, parser):
        prompt = "Create a top-down view of a luxury watch with warm lighting and photorealistic style"
        intent = await parser.parse(prompt, use_llm_enhancement=False)
        
        assert "watch" in intent.subject.lower()
        assert intent.camera_angle == "top-down"
        assert intent.lighting_type == "warm"
        assert intent.style == "photorealistic"
    
    async def test_chain_execution(self, parser):
        prompt = "aerial shot of a city at golden hour with dramatic lighting"
        intent = await parser.parse(prompt, use_llm_enhancement=False)
        
        # Multiple extractors should have worked
        assert intent.camera_angle == "aerial"
        assert intent.lighting_type in ["dramatic", "golden-hour"]


@pytest.mark.asyncio
class TestIntegration:
    """Integration tests"""
    
    async def test_end_to_end_parsing(self):
        parser = IntentParserService(use_llm=False)
        
        test_cases = [
            {
                "prompt": "close-up of a red rose with soft natural lighting",
                "expected": {
                    "camera_distance": "close-up",
                    "lighting_type": ["soft", "natural"]
                }
            },
            {
                "prompt": "wide shot of mountains at sunset",
                "expected": {
                    "camera_distance": "wide"
                }
            }
        ]
        
        for case in test_cases:
            intent = await parser.parse(case["prompt"], use_llm_enhancement=False)
            
            for key, value in case["expected"].items():
                actual = getattr(intent, key)
                if isinstance(value, list):
                    assert actual in value
                else:
                    assert actual == value
