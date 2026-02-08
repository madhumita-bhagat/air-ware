"""
Geolocation service using ipwho.is API.
"""
import httpx
from fastapi import HTTPException
from loguru import logger
from models.schemas import LocationInfo
from utils.cache import cached, geo_cache
from typing import Optional


@cached(geo_cache)
async def get_location_from_ip(ip: str, timeout: float = 10.0) -> LocationInfo:
    """
    Get geographic location from IP address using ipwho.is.
    
    Args:
        ip: IP address to geolocate
        timeout: Request timeout in seconds
        
    Returns:
        LocationInfo object with city, region, country, lat, lon
        
    Raises:
        HTTPException: If geolocation fails
    """
    url = f"https://ipwho.is/{ip}"
    
    try:
        logger.info(f"Fetching geolocation for IP: {ip}")
        
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            
            # Check if request was successful
            if not data.get("success", True):
                error_msg = data.get("message", "Unknown error")
                logger.error(f"Geolocation API error: {error_msg}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Geolocation failed: {error_msg}"
                )
            
            # Extract location data
            location = LocationInfo(
                city=data.get("city", "Unknown"),
                region=data.get("region", "Unknown"),
                country=data.get("country", "Unknown"),
                lat=data.get("latitude", 0.0),
                lon=data.get("longitude", 0.0)
            )
            
            logger.info(f"Location found: {location.city}, {location.region}, {location.country}")
            return location
            
    except httpx.TimeoutException:
        logger.error(f"Timeout while fetching geolocation for IP: {ip}")
        raise HTTPException(
            status_code=504,
            detail="Geolocation service timeout"
        )
    except httpx.HTTPError as e:
        logger.error(f"HTTP error while fetching geolocation: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"Geolocation service error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in geolocation: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Geolocation failed: {str(e)}"
        )


@cached(geo_cache)
async def get_location_from_city(city_name: str, timeout: float = 10.0) -> LocationInfo:
    """
    Get geographic coordinates from city name using geocoding.
    
    This is a bonus feature for the /aqi/by-city endpoint.
    Uses a simple approach with Open-Meteo geocoding API.
    
    Args:
        city_name: Name of the city
        timeout: Request timeout in seconds
        
    Returns:
        LocationInfo object with coordinates
        
    Raises:
        HTTPException: If city not found or geocoding fails
    """
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city_name,
        "count": 1,
        "language": "en",
        "format": "json"
    }
    
    try:
        logger.info(f"Geocoding city: {city_name}")
        
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Check if results found
            results = data.get("results", [])
            if not results:
                logger.warning(f"City not found: {city_name}")
                raise HTTPException(
                    status_code=404,
                    detail=f"City not found: {city_name}"
                )
            
            # Extract first result
            result = results[0]
            location = LocationInfo(
                city=result.get("name", city_name),
                region=result.get("admin1", "Unknown"),
                country=result.get("country", "Unknown"),
                lat=result.get("latitude", 0.0),
                lon=result.get("longitude", 0.0)
            )
            
            logger.info(f"City geocoded: {location.city}, {location.country} ({location.lat}, {location.lon})")
            return location
            
    except httpx.TimeoutException:
        logger.error(f"Timeout while geocoding city: {city_name}")
        raise HTTPException(
            status_code=504,
            detail="Geocoding service timeout"
        )
    except httpx.HTTPError as e:
        logger.error(f"HTTP error while geocoding: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"Geocoding service error: {str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in geocoding: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Geocoding failed: {str(e)}"
        )
