"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional


class LocationInfo(BaseModel):
    """Geographic location information."""
    city: str = Field(..., description="City name")
    region: str = Field(..., description="Region or state name")
    country: str = Field(..., description="Country name")
    lat: float = Field(..., description="Latitude coordinate")
    lon: float = Field(..., description="Longitude coordinate")


class AQIInfo(BaseModel):
    """Air Quality Index information."""
    value: int = Field(..., description="AQI numeric value", ge=0)
    category: str = Field(..., description="Human-readable AQI category")


class AQIResponse(BaseModel):
    """Complete AQI response combining IP, location, and AQI data."""
    ip: str = Field(..., description="Client IP address")
    location: LocationInfo = Field(..., description="Geographic location")
    aqi: AQIInfo = Field(..., description="Air quality information")
    source: str = Field(default="open-meteo", description="AQI data provider")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(default="ok", description="Service health status")


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
