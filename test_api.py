"""
Test script for AirAware API endpoints.
Run this script while the server is running to test all endpoints.
"""
import requests
import json
from datetime import datetime


def print_response(title, response):
    """Pretty print API response."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)
    print(f"Status Code: {response.status_code}")
    print(f"Response Time: {response.elapsed.total_seconds():.2f}s")
    print("\nResponse Body:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    print("=" * 60)


def main():
    """Test all API endpoints."""
    base_url = "http://localhost:8000"
    
    print("\n" + "🌟" * 30)
    print("  AirAware API Testing")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("🌟" * 30)
    
    # Test 1: Root endpoint
    try:
        response = requests.get(f"{base_url}/")
        print_response("TEST 1: Root Endpoint (GET /)", response)
    except Exception as e:
        print(f"\n❌ Error testing root endpoint: {e}")
    
    # Test 2: Health check
    try:
        response = requests.get(f"{base_url}/health")
        print_response("TEST 2: Health Check (GET /health)", response)
    except Exception as e:
        print(f"\n❌ Error testing health endpoint: {e}")
    
    # Test 3: Get AQI for current location
    try:
        print("\n⏳ Fetching AQI for current location (may take a few seconds)...")
        response = requests.get(f"{base_url}/aqi", timeout=15)
        print_response("TEST 3: AQI for Current Location (GET /aqi)", response)
    except Exception as e:
        print(f"\n❌ Error testing AQI endpoint: {e}")
    
    # Test 4: Get AQI by city - Delhi
    try:
        print("\n⏳ Fetching AQI for Delhi...")
        response = requests.get(f"{base_url}/aqi/by-city", params={"name": "Delhi"}, timeout=15)
        print_response("TEST 4: AQI by City - Delhi (GET /aqi/by-city?name=Delhi)", response)
    except Exception as e:
        print(f"\n❌ Error testing AQI by city (Delhi): {e}")
    
    # Test 5: Get AQI by city - Mumbai
    try:
        print("\n⏳ Fetching AQI for Mumbai...")
        response = requests.get(f"{base_url}/aqi/by-city", params={"name": "Mumbai"}, timeout=15)
        print_response("TEST 5: AQI by City - Mumbai (GET /aqi/by-city?name=Mumbai)", response)
    except Exception as e:
        print(f"\n❌ Error testing AQI by city (Mumbai): {e}")
    
    # Test 6: Error handling - Invalid city
    try:
        print("\n⏳ Testing error handling with invalid city...")
        response = requests.get(f"{base_url}/aqi/by-city", params={"name": "InvalidCityXYZ123"}, timeout=15)
        print_response("TEST 6: Error Handling - Invalid City", response)
    except Exception as e:
        print(f"\n❌ Error testing invalid city: {e}")
    
    # Test 7: Cache statistics
    try:
        response = requests.get(f"{base_url}/cache-stats")
        print_response("TEST 7: Cache Statistics (GET /cache-stats)", response)
    except Exception as e:
        print(f"\n❌ Error testing cache stats: {e}")
    
    # Test 8: Repeat AQI request to test caching
    try:
        print("\n⏳ Repeating AQI request to test cache (should be faster)...")
        response = requests.get(f"{base_url}/aqi/by-city", params={"name": "Delhi"}, timeout=15)
        print_response("TEST 8: Cache Test - Repeat Delhi Request", response)
        print("\n💡 Check server logs for 'Cache HIT' message!")
    except Exception as e:
        print(f"\n❌ Error testing cache: {e}")
    
    print("\n" + "✅" * 30)
    print("  Testing Complete!")
    print("✅" * 30 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Testing interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
