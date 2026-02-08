"""
IP address detection and validation service.
"""
from fastapi import Request, HTTPException
from loguru import logger
import httpx
import ipaddress
from typing import Optional


async def get_client_ip(request: Request) -> str:
    """
    Extract client IP address from request.
    
    Checks headers in order:
    1. X-Forwarded-For (proxy/load balancer)
    2. X-Real-IP (nginx)
    3. request.client.host (direct connection)
    
    Args:
        request: FastAPI request object
        
    Returns:
        Client IP address as string
        
    Raises:
        HTTPException: If IP cannot be determined or is invalid
    """
    # Check X-Forwarded-For header (may contain multiple IPs)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take the first IP in the chain (original client)
        ip = forwarded_for.split(",")[0].strip()
        logger.debug(f"IP from X-Forwarded-For: {ip}")
        return ip
    
    # Check X-Real-IP header
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        logger.debug(f"IP from X-Real-IP: {real_ip}")
        return real_ip
    
    # Fallback to direct client host
    if request.client and request.client.host:
        ip = request.client.host
        logger.debug(f"IP from request.client.host: {ip}")
        return ip
    
    logger.error("Unable to determine client IP address")
    raise HTTPException(status_code=400, detail="Unable to determine client IP address")


async def get_public_ip() -> str:
    """
    Get the public IP address of this server using api.ipify.org.
    
    This is useful for testing when running locally behind NAT.
    
    Returns:
        Public IP address as string
        
    Raises:
        HTTPException: If unable to fetch public IP
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get("https://api.ipify.org?format=json")
            response.raise_for_status()
            data = response.json()
            ip = data.get("ip")
            
            if not ip:
                raise HTTPException(status_code=500, detail="Failed to get public IP")
            
            logger.info(f"Public IP detected: {ip}")
            return ip
            
    except httpx.HTTPError as e:
        logger.error(f"Error fetching public IP: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch public IP: {str(e)}")


def is_private_ip(ip: str) -> bool:
    """
    Check if an IP address is private/local.
    
    Args:
        ip: IP address string
        
    Returns:
        True if IP is private, False otherwise
    """
    try:
        ip_obj = ipaddress.ip_address(ip)
        return ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local
    except ValueError:
        logger.warning(f"Invalid IP address format: {ip}")
        return False


async def resolve_ip_for_geolocation(request: Request) -> str:
    """
    Resolve the best IP address to use for geolocation.
    
    If the detected IP is private/local, fetch the public IP instead.
    
    Args:
        request: FastAPI request object
        
    Returns:
        IP address suitable for geolocation
    """
    client_ip = await get_client_ip(request)
    
    # Check if IP is private
    if is_private_ip(client_ip):
        logger.warning(f"Detected private IP: {client_ip}, fetching public IP instead")
        return await get_public_ip()
    
    return client_ip
