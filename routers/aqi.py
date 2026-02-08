"""
AQI router with endpoints for air quality information.
"""
from fastapi import APIRouter, Request, HTTPException, Query
from loguru import logger
from models.schemas import AQIResponse, HealthResponse, ErrorResponse
from services import (
    resolve_ip_for_geolocation,
    get_location_from_ip,
    get_location_from_city,
    get_aqi_by_coordinates
)
import os


router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        HealthResponse with status "ok"
    """
    logger.debug("Health check requested")
    return HealthResponse(status="ok")


@router.get(
    "/aqi",
    response_model=AQIResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        504: {"model": ErrorResponse}
    },
    tags=["AQI"]
)
async def get_aqi(request: Request):
    """
    Get Air Quality Index for client's current location.
    
    Flow:
    1. Extract client IP from request headers
    2. Resolve IP to geographic location (city, region, country, lat, lon)
    3. Fetch AQI data using coordinates
    4. Return aggregated response
    
    Args:
        request: FastAPI request object
        
    Returns:
        AQIResponse with IP, location, and AQI data
    """
    try:
        # Get timeout from environment
        timeout = float(os.getenv("API_TIMEOUT_SECONDS", "10"))
        
        # Step 1: Resolve IP address
        logger.info("Processing AQI request for client IP")
        ip = await resolve_ip_for_geolocation(request)
        
        # Step 2: Get location from IP
        location = await get_location_from_ip(ip, timeout=timeout)
        
        # Step 3: Get AQI from coordinates
        aqi = await get_aqi_by_coordinates(
            lat=location.lat,
            lon=location.lon,
            timeout=timeout
        )
        
        # Step 4: Build and return response
        response = AQIResponse(
            ip=ip,
            location=location,
            aqi=aqi,
            source="open-meteo"
        )
        
        logger.info(f"AQI request completed for {ip}: AQI={aqi.value} ({aqi.category})")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_aqi: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/aqi/by-city",
    response_model=AQIResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
        504: {"model": ErrorResponse}
    },
    tags=["AQI"]
)
async def get_aqi_by_city(
    name: str = Query(..., description="City name to lookup", min_length=1)
):
    """
    Get Air Quality Index by city name (Bonus Feature).
    
    Flow:
    1. Geocode city name to coordinates
    2. Fetch AQI data using coordinates
    3. Return aggregated response
    
    Args:
        name: City name to lookup
        
    Returns:
        AQIResponse with location and AQI data
    """
    try:
        # Get timeout from environment
        timeout = float(os.getenv("API_TIMEOUT_SECONDS", "10"))
        
        logger.info(f"Processing AQI request for city: {name}")
        
        # Step 1: Geocode city to location
        location = await get_location_from_city(name, timeout=timeout)
        
        # Step 2: Get AQI from coordinates
        aqi = await get_aqi_by_coordinates(
            lat=location.lat,
            lon=location.lon,
            timeout=timeout
        )
        
        # Step 3: Build and return response
        response = AQIResponse(
            ip="N/A",  # Not applicable for city-based lookup
            location=location,
            aqi=aqi,
            source="open-meteo"
        )
        
        logger.info(f"AQI request completed for {name}: AQI={aqi.value} ({aqi.category})")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in get_aqi_by_city: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
