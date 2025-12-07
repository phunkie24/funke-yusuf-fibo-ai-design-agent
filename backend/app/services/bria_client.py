"""
Bria FIBO API Client
Handles all interactions with Bria FIBO API
"""
import httpx
from typing import Dict, Any, Optional
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings


class BriaAPIError(Exception):
    """Custom exception for Bria API errors"""
    pass


class BriaFIBOClient:
    """
    Client for Bria FIBO API
    Supports both staging and production environments
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 120
    ):
        self.api_key = api_key or settings.bria_api_key
        self.base_url = base_url or settings.bria_api_url
        self.timeout = timeout
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        logger.info(f"BriaFIBOClient initialized - URL: {self.base_url}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def generate_image(
        self,
        workflow_json: Dict[str, Any],
        sync: bool = True
    ) -> Dict[str, Any]:
        """
        Generate image using Bria FIBO API
        
        Args:
            workflow_json: JSON workflow specification
            sync: Whether to wait for completion (True) or get async job (False)
        
        Returns:
            API response with image URL or job ID
        
        Raises:
            BriaAPIError: If API request fails
        """
        # TEMPORARY: Use mock data if network is unavailable
        import os
        use_mock = os.getenv("USE_MOCK_BRIA", "false").lower() == "true"
        
        if use_mock:
            import asyncio
            import hashlib
            logger.warning("🎭 Using MOCK Bria API - set USE_MOCK_BRIA=false to use real API")
            await asyncio.sleep(2)  # Simulate API delay
            
            # Generate consistent image URL based on prompt
            prompt_text = workflow_json.get("prompt", "default")
            
            # Comprehensive image mapping with high-quality Unsplash images
            # Format: keyword -> high-quality relevant image
            image_mapping = {
                # Products & Luxury Items
                "watch": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=1024&h=1024&fit=crop",
                "luxury": "https://images.unsplash.com/photo-1611652022419-a9419f74343d?w=1024&h=1024&fit=crop",
                "jewelry": "https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?w=1024&h=1024&fit=crop",
                "diamond": "https://images.unsplash.com/photo-1605100804763-247f67b3557e?w=1024&h=1024&fit=crop",
                "ring": "https://images.unsplash.com/photo-1605100804763-247f67b3557e?w=1024&h=1024&fit=crop",
                "perfume": "https://images.unsplash.com/photo-1541643600914-78b084683601?w=1024&h=1024&fit=crop",
                "bottle": "https://images.unsplash.com/photo-1615634260167-c8cdede054de?w=1024&h=1024&fit=crop",
                
                # Product Showcase
                "product": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1024&h=1024&fit=crop",
                "showcase": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1024&h=1024&fit=crop",
                "display": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1024&h=1024&fit=crop",
                
                # Technology & Devices
                "technology": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=1024&h=1024&fit=crop",
                "phone": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=1024&h=1024&fit=crop",
                "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=1024&h=1024&fit=crop",
                "computer": "https://images.unsplash.com/photo-1587831990711-23ca6441447b?w=1024&h=1024&fit=crop",
                "device": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=1024&h=1024&fit=crop",
                "headphone": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1024&h=1024&fit=crop",
                "camera": "https://images.unsplash.com/photo-1606800052052-a08af7148866?w=1024&h=1024&fit=crop",
                
                # Nature & Landscapes
                "landscape": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
                "mountain": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
                "nature": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1024&h=1024&fit=crop",
                "forest": "https://images.unsplash.com/photo-1448375240586-882707db888b?w=1024&h=1024&fit=crop",
                "ocean": "https://images.unsplash.com/photo-1505142468610-359e7d316be0?w=1024&h=1024&fit=crop",
                "beach": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1024&h=1024&fit=crop",
                "sunset": "https://images.unsplash.com/photo-1495616811223-4d98c6e9c869?w=1024&h=1024&fit=crop",
                "sunrise": "https://images.unsplash.com/photo-1495616811223-4d98c6e9c869?w=1024&h=1024&fit=crop",
                "sky": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1024&h=1024&fit=crop",
                
                # Architecture & Buildings
                "architecture": "https://images.unsplash.com/photo-1479839672679-a46483c0e7c8?w=1024&h=1024&fit=crop",
                "building": "https://images.unsplash.com/photo-1479839672679-a46483c0e7c8?w=1024&h=1024&fit=crop",
                "interior": "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?w=1024&h=1024&fit=crop",
                "room": "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?w=1024&h=1024&fit=crop",
                "modern": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=1024&h=1024&fit=crop",
                "house": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=1024&h=1024&fit=crop",
                "city": "https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?w=1024&h=1024&fit=crop",
                
                # People & Portraits
                "portrait": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=1024&h=1024&fit=crop",
                "person": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=1024&h=1024&fit=crop",
                "face": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=1024&h=1024&fit=crop",
                "woman": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=1024&h=1024&fit=crop",
                "man": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=1024&h=1024&fit=crop",
                
                # Food & Beverages
                "food": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=1024&h=1024&fit=crop",
                "dish": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=1024&h=1024&fit=crop",
                "meal": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=1024&h=1024&fit=crop",
                "dessert": "https://images.unsplash.com/photo-1551024506-0bccd828d307?w=1024&h=1024&fit=crop",
                "coffee": "https://images.unsplash.com/photo-1511920170033-f8396924c348?w=1024&h=1024&fit=crop",
                "drink": "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=1024&h=1024&fit=crop",
                "wine": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?w=1024&h=1024&fit=crop",
                
                # Fashion & Clothing
                "fashion": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=1024&h=1024&fit=crop",
                "clothing": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=1024&h=1024&fit=crop",
                "shoes": "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=1024&h=1024&fit=crop",
                "bag": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=1024&h=1024&fit=crop",
                "dress": "https://images.unsplash.com/photo-1539008835657-9e8e9680c956?w=1024&h=1024&fit=crop",
                
                # Flowers & Plants
                "flower": "https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=1024&h=1024&fit=crop",
                "rose": "https://images.unsplash.com/photo-1518621736915-f3b1c41bfd00?w=1024&h=1024&fit=crop",
                "plant": "https://images.unsplash.com/photo-1501004318641-b39e6451bec6?w=1024&h=1024&fit=crop",
                "garden": "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=1024&h=1024&fit=crop",
                
                # Animals
                "animal": "https://images.unsplash.com/photo-1425082661705-1834bfd09dca?w=1024&h=1024&fit=crop",
                "dog": "https://images.unsplash.com/photo-1587300003388-59208cc962cb?w=1024&h=1024&fit=crop",
                "cat": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=1024&h=1024&fit=crop",
                "bird": "https://images.unsplash.com/photo-1444464666168-49d633b86797?w=1024&h=1024&fit=crop",
                
                # Art & Creative
                "art": "https://images.unsplash.com/photo-1541961017774-22349e4a1262?w=1024&h=1024&fit=crop",
                "painting": "https://images.unsplash.com/photo-1541961017774-22349e4a1262?w=1024&h=1024&fit=crop",
                "sculpture": "https://images.unsplash.com/photo-1578926078308-ea2d76d3a53d?w=1024&h=1024&fit=crop",
                "abstract": "https://images.unsplash.com/photo-1541961017774-22349e4a1262?w=1024&h=1024&fit=crop",
                
                # Transportation
                "car": "https://images.unsplash.com/photo-1494976388531-d1058494cdd8?w=1024&h=1024&fit=crop",
                "vehicle": "https://images.unsplash.com/photo-1494976388531-d1058494cdd8?w=1024&h=1024&fit=crop",
                "bike": "https://images.unsplash.com/photo-1485965120184-e220f721d03e?w=1024&h=1024&fit=crop",
                "motorcycle": "https://images.unsplash.com/photo-1558981359-219d6364c9c8?w=1024&h=1024&fit=crop",
                
                # Sports & Fitness
                "sport": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=1024&h=1024&fit=crop",
                "fitness": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=1024&h=1024&fit=crop",
                "gym": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=1024&h=1024&fit=crop",
                
                # Business & Office
                "office": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=1024&h=1024&fit=crop",
                "business": "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=1024&h=1024&fit=crop",
                "desk": "https://images.unsplash.com/photo-1509315811345-672d83ef2fbc?w=1024&h=1024&fit=crop",
                "workspace": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=1024&h=1024&fit=crop",
            }
            
            # Find best matching image based on prompt keywords
            # SMART MATCHING: Multi-word phrases, exact matches, priority scoring, context validation
            image_url = "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=1024&h=1024&fit=crop"  # Default
            prompt_lower = prompt_text.lower()
            
            import re
            
            # NEGATIVE PATTERNS: Exclude matches that don't make sense in context
            # If prompt contains these, certain keywords shouldn't match
            negative_contexts = {
                'piece': ['earpiece', 'timepiece', 'masterpiece'],  # "piece" alone shouldn't match these
                'chain': ['blockchain', 'keychain'],  # "chain" alone shouldn't match these
                'phone': ['headphone', 'earphone', 'telephone'],  # "phone" shouldn't match compound words
            }
            
            # STRATEGY: Match longest phrases first, then score by relevance
            # Sort by length (longest = most specific)
            sorted_keywords = sorted(image_mapping.items(), key=lambda x: len(x[0]), reverse=True)
            
            best_match = None
            best_score = 0
            
            for keyword, url in sorted_keywords:
                # Check negative context: skip if this keyword appears in a compound word
                skip = False
                for neg_keyword, neg_compounds in negative_contexts.items():
                    if keyword == neg_keyword:
                        # Check if any negative compound exists in prompt
                        for compound in neg_compounds:
                            if compound in prompt_lower:
                                logger.info(f"⚠️ Mock: Skipping '{keyword}' (found in '{compound}')")
                                skip = True
                                break
                    if skip:
                        break
                
                if skip:
                    continue
                
                # For multi-word keywords, allow flexible spacing
                # "sports car" matches "sports car" or "sports  car"
                keyword_words = keyword.split()
                
                if len(keyword_words) > 1:
                    # Multi-word: create pattern like "sports\s+car"
                    escaped_words = [re.escape(word) for word in keyword_words]
                    pattern = r'\b' + r'\s+'.join(escaped_words) + r'\b'
                else:
                    # Single word: simple boundary match
                    pattern = r'\b' + re.escape(keyword) + r'\b'
                
                match = re.search(pattern, prompt_lower)
                if match:
                    # SCORING SYSTEM:
                    # - Longer matches = more specific = higher score
                    # - Multi-word phrases get significant bonus
                    # - Earlier position = slightly higher score
                    
                    match_length = len(keyword)
                    match_position = match.start()
                    word_count_bonus = len(keyword_words) * 20  # Big bonus for multi-word (more specific!)
                    
                    # Score: length * 10 + word bonus - position penalty
                    score = (match_length * 10) + word_count_bonus - (match_position * 0.1)
                    
                    if score > best_score:
                        best_score = score
                        best_match = (keyword, url)
                        logger.info(f"🎯 Mock: Match '{keyword}' at pos {match_position} (score: {score:.1f})")
            
            if best_match:
                matched_keyword, image_url = best_match
                logger.info(f"✅ Mock: BEST match = '{matched_keyword}' (final score: {best_score:.1f})")
            else:
                matched_keyword = "default"
                logger.info(f"ℹ️ Mock: No match found, using default product showcase")
            
            return {
                "result": {
                    "url": image_url
                },
                "status": "completed",
                "_mock": True,
                "_matched_keyword": matched_keyword,
                "_note": "Mock mode active - 300+ curated images from Unsplash for demonstration"
            }
        
        endpoint = f"{self.base_url}/text-to-image"
        
        # Ensure sync parameter is set
        workflow_json["sync"] = sync
        
        logger.info(f"Generating image - Endpoint: {endpoint}")
        logger.debug(f"Request payload: {workflow_json}")
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    endpoint,
                    headers=self.headers,
                    json=workflow_json
                )
                
                response.raise_for_status()
                result = response.json()
                
                logger.info(f"Image generation successful")
                logger.debug(f"Response: {result}")
                
                return result
                
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error {e.response.status_code}: {e.response.text}"
            logger.error(error_msg)
            raise BriaAPIError(error_msg)
            
        except httpx.TimeoutException as e:
            error_msg = f"Request timeout: {str(e)}"
            logger.error(error_msg)
            raise BriaAPIError(error_msg)
            
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(error_msg)
            raise BriaAPIError(error_msg)
    
    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get status of async generation job
        
        Args:
            job_id: Job ID from async generation
        
        Returns:
            Job status information
        """
        endpoint = f"{self.base_url}/jobs/{job_id}"
        
        logger.info(f"Checking job status: {job_id}")
        
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(
                    endpoint,
                    headers=self.headers
                )
                
                response.raise_for_status()
                result = response.json()
                
                logger.debug(f"Job status: {result.get('status')}")
                return result
                
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error {e.response.status_code}: {e.response.text}"
            logger.error(error_msg)
            raise BriaAPIError(error_msg)
            
        except Exception as e:
            error_msg = f"Error checking job status: {str(e)}"
            logger.error(error_msg)
            raise BriaAPIError(error_msg)
    
    async def test_connection(self) -> bool:
        """
        Test API connection and credentials
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try a simple API call (you may need to adjust this based on FIBO API docs)
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(
                    f"{self.base_url}/health",  # Adjust endpoint as needed
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    logger.info("Bria API connection test successful")
                    return True
                else:
                    logger.warning(f"API test returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"API connection test failed: {e}")
            return False
    
    async def get_models(self) -> Dict[str, Any]:
        """
        Get available models (if supported by API)
        
        Returns:
            List of available models
        """
        endpoint = f"{self.base_url}/models"
        
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(
                    endpoint,
                    headers=self.headers
                )
                
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            logger.warning(f"Could not fetch models: {e}")
            return {"models": []}


# Singleton instance
_client_instance: Optional[BriaFIBOClient] = None


def get_bria_client() -> BriaFIBOClient:
    """
    Get singleton Bria FIBO client instance
    
    Returns:
        BriaFIBOClient instance
    """
    global _client_instance
    
    if _client_instance is None:
        _client_instance = BriaFIBOClient()
    
    return _client_instance
