"""
Air Quality Index (AQI) service using Open-Meteo Air Quality API.
"""
import httpx
from fastapi import HTTPException
from loguru import logger
from models.schemas import AQIInfo
from utils.cache import cached, aqi_cache


def categorize_aqi(aqi_value: int) -> str:
    """
    Map AQI numeric value to human-readable category.
    
    Based on US EPA AQI categories:
    - 0-50: Good
    - 51-100: Moderate
    - 101-150: Unhealthy for Sensitive Groups
    - 151-200: Unhealthy
    - 201-300: Very Unhealthy
    - 301+: Hazardous
    
    Args:
        aqi_value: Numeric AQI value
        
    Returns:
        Category string
    """
    if aqi_value <= 50:
        return "Good"
    elif aqi_value <= 100:
        return "Moderate"
    elif aqi_value <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi_value <= 200:
        return "Unhealthy"
    elif aqi_value <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"


@cached(aqi_cache)
async def get_aqi_by_coordinates(lat: float, lon: float, timeout: float = 10.0) -> AQIInfo:
    """
    Fetch Air Quality Index data using geographic coordinates.
    
    Uses Open-Meteo Air Quality API to get US AQI value.
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
        timeout: Request timeout in seconds
        
    Returns:
        AQIInfo object with value and category
        
    Raises:
        HTTPException: If AQI data fetch fails
    """
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "us_aqi",
        "timezone": "auto"
    }
    
    try:
        logger.info(f"Fetching AQI for coordinates: ({lat}, {lon})")
        
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Extract current AQI value
            current = data.get("current", {})
            aqi_value = current.get("us_aqi")
            
            if aqi_value is None:
                logger.error("AQI value not found in API response")
                raise HTTPException(
                    status_code=500,
                    detail="AQI data not available for this location"
                )
            
            # Round to integer
            aqi_value = int(round(aqi_value))
            
            # Categorize AQI
            category = categorize_aqi(aqi_value)
            
            aqi_info = AQIInfo(
                value=aqi_value,
                category=category
            )
            
            logger.info(f"AQI retrieved: {aqi_value} ({category})")
            return aqi_info
            
    except httpx.TimeoutException:
        logger.error(f"Timeout while fetching AQI for coordinates: ({lat}, {lon})")
        raise HTTPException(
            status_code=504,
            detail="AQI service timeout"
        )
    except httpx.HTTPError as e:
        logger.error(f"HTTP error while fetching AQI: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"AQI service error: {str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error fetching AQI: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"AQI fetch failed: {str(e)}"
        )
