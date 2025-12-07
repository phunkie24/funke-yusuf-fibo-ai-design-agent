"""
Mock Bria FIBO Client - For testing when API is unavailable
Replace the real client temporarily to test the UI workflow
"""
import asyncio
from typing import Dict, Any
from loguru import logger


class MockBriaFIBOClient:
    """
    Mock client that returns fake images
    Use this to test the UI while debugging real API
    """
    
    def __init__(self, api_key=None, base_url=None, timeout=120):
        logger.warning("🎭 Using MOCK Bria client - replace with real client for production!")
        self.api_key = api_key
        self.base_url = base_url
    
    async def generate_image(
        self,
        workflow_json: Dict[str, Any],
        sync: bool = True
    ) -> Dict[str, Any]:
        """
        Return mock image data
        """
        logger.info("🎭 Mock: Generating fake image...")
        
        # Simulate API delay
        await asyncio.sleep(2)
        
        # Return mock response
        return {
            "result": {
                "url": "https://via.placeholder.com/1024x1024.png?text=Mock+Generated+Image"
            },
            "status": "completed",
            "message": "This is a MOCK image - replace with real Bria API"
        }
    
    async def test_connection(self) -> bool:
        """Mock connection test"""
        logger.info("🎭 Mock: Connection test passed (fake)")
        return True


# To use the mock client, temporarily replace in bria_client.py:
# 
# Change this:
#   _client_instance = BriaFIBOClient()
#
# To this:
#   _client_instance = MockBriaFIBOClient()
