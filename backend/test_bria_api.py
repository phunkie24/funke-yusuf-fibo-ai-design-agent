#!/usr/bin/env python3
"""
Bria API Test Script
Tests your Bria API configuration
"""
import os
import sys
import httpx
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API credentials
staging_key = os.getenv("BRIA_STAGING_API_KEY")
prod_key = os.getenv("BRIA_PROD_API_KEY")
use_staging = os.getenv("USE_BRIA_STAGING", "true").lower() == "true"

staging_url = os.getenv("BRIA_STAGING_URL", "https://api-staging.bria.ai/v1")
prod_url = os.getenv("BRIA_PROD_URL", "https://api.bria.ai/v1")

print("=" * 60)
print("BRIA API CONFIGURATION TEST")
print("=" * 60)

# Show configuration
print(f"\n📋 Configuration:")
print(f"   USE_BRIA_STAGING: {use_staging}")
print(f"   Staging API Key: {'✅ Set' if staging_key else '❌ Missing'}")
print(f"   Production API Key: {'✅ Set' if prod_key else '❌ Missing'}")

# Determine which to use
api_key = staging_key if use_staging else prod_key
api_url = staging_url if use_staging else prod_url

print(f"\n🎯 Active Configuration:")
print(f"   Environment: {'STAGING' if use_staging else 'PRODUCTION'}")
print(f"   API URL: {api_url}")
print(f"   API Key: {api_key[:20] if api_key else 'MISSING'}...")

if not api_key:
    print("\n❌ ERROR: No API key found!")
    print("\nPlease set the appropriate API key in your .env file:")
    if use_staging:
        print("   BRIA_STAGING_API_KEY=your-staging-key-here")
    else:
        print("   BRIA_PROD_API_KEY=your-production-key-here")
    sys.exit(1)

print(f"\n🔄 Testing API connection...")

async def test_api():
    """Test the Bria API"""
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Test 1: Check if API is reachable
    print("\n1️⃣  Testing API reachability...")
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Try a simple request (adjust endpoint based on Bria docs)
            test_payload = {
                "prompt": "test image",
                "num_results": 1,
                "sync": True
            }
            
            response = await client.post(
                f"{api_url}/text-to-image",
                headers=headers,
                json=test_payload
            )
            
            print(f"   Status Code: {response.status_code}")
            print(f"   Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("   ✅ API is reachable and working!")
                print(f"   Response: {response.json()}")
                return True
            elif response.status_code == 401:
                print("   ❌ Authentication failed - Invalid API key")
                print(f"   Response: {response.text}")
                return False
            elif response.status_code == 404:
                print("   ❌ Endpoint not found - URL may be incorrect")
                print(f"   Response: {response.text}")
                return False
            else:
                print(f"   ⚠️  Unexpected status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except httpx.ConnectError as e:
        print(f"   ❌ Connection failed: {e}")
        print("   Check if the API URL is correct and accessible")
        return False
    except httpx.TimeoutException as e:
        print(f"   ❌ Request timeout: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Unexpected error: {e}")
        return False

# Run the test
try:
    result = asyncio.run(test_api())
    
    if result:
        print("\n" + "=" * 60)
        print("✅ SUCCESS - Bria API is configured correctly!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ FAILED - Please check the issues above")
        print("=" * 60)
        print("\n💡 Common issues:")
        print("   1. Invalid or expired API key")
        print("   2. Wrong API URL (staging vs production)")
        print("   3. API key doesn't have permissions")
        print("   4. Network/firewall blocking the connection")
        
except KeyboardInterrupt:
    print("\n\n⚠️  Test interrupted by user")
    sys.exit(1)
