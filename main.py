"""
AirAware: Location-based AQI Service using FastAPI

A production-ready FastAPI backend that determines client geographic location
from IP address and retrieves real-time air quality information.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from loguru import logger
import os

from routers import aqi_router
from utils import setup_logging, get_cache_stats

# Load environment variables
load_dotenv()

# Setup logging
log_level = os.getenv("LOG_LEVEL", "INFO")
setup_logging(log_level)

# Create FastAPI app
app = FastAPI(
    title="AirAware API",
    description="Location-based Air Quality Index (AQI) Service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info("=" * 60)
    logger.info("AirAware API Starting Up")
    logger.info("=" * 60)
    logger.info(f"Log Level: {log_level}")
    logger.info(f"Cache TTL: {os.getenv('CACHE_TTL_SECONDS', '900')} seconds")
    logger.info(f"API Timeout: {os.getenv('API_TIMEOUT_SECONDS', '10')} seconds")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("=" * 60)
    logger.info("AirAware API Shutting Down")
    
    # Log cache statistics
    cache_stats = get_cache_stats()
    logger.info(f"Cache Statistics: {cache_stats}")
    
    logger.info("=" * 60)


# Include routers
app.include_router(aqi_router, prefix="", tags=["AQI"])


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        Welcome message and available endpoints
    """
    return {
        "message": "Welcome to AirAware API",
        "description": "Location-based Air Quality Index (AQI) Service",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "aqi_current": "/aqi",
            "aqi_by_city": "/aqi/by-city?name={city_name}",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }


@app.get("/cache-stats", tags=["Debug"])
async def cache_statistics():
    """
    Get cache statistics (for debugging).
    
    Returns:
        Cache usage statistics
    """
    stats = get_cache_stats()
    logger.debug(f"Cache stats requested: {stats}")
    return stats


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Global exception handler for unhandled errors.
    
    Args:
        request: Request object
        exc: Exception object
        
    Returns:
        JSON error response
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=log_level.lower()
    )
