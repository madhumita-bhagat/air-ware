"""
Caching utilities using cachetools.
"""
from cachetools import TTLCache
from functools import wraps
from typing import Callable, Any
from loguru import logger
import hashlib
import json


# Global cache instances
geo_cache = TTLCache(maxsize=1000, ttl=900)  # 15 minutes TTL
aqi_cache = TTLCache(maxsize=1000, ttl=900)  # 15 minutes TTL


def generate_cache_key(*args, **kwargs) -> str:
    """
    Generate a unique cache key from function arguments.
    
    Args:
        *args: Positional arguments
        **kwargs: Keyword arguments
        
    Returns:
        MD5 hash of the arguments as cache key
    """
    key_data = {
        "args": args,
        "kwargs": kwargs
    }
    key_string = json.dumps(key_data, sort_keys=True, default=str)
    return hashlib.md5(key_string.encode()).hexdigest()


def cached(cache: TTLCache):
    """
    Decorator for caching function results with TTL.
    
    Args:
        cache: TTLCache instance to use
        
    Returns:
        Decorated function with caching
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            cache_key = generate_cache_key(*args, **kwargs)
            
            # Check cache
            if cache_key in cache:
                logger.debug(f"Cache HIT for {func.__name__}: {cache_key[:8]}...")
                return cache[cache_key]
            
            # Cache miss - call function
            logger.debug(f"Cache MISS for {func.__name__}: {cache_key[:8]}...")
            result = await func(*args, **kwargs)
            
            # Store in cache
            cache[cache_key] = result
            logger.debug(f"Cached result for {func.__name__}: {cache_key[:8]}...")
            
            return result
        
        return wrapper
    return decorator


def get_cache_stats() -> dict:
    """
    Get statistics about cache usage.
    
    Returns:
        Dictionary with cache statistics
    """
    return {
        "geo_cache": {
            "size": len(geo_cache),
            "maxsize": geo_cache.maxsize,
            "ttl": geo_cache.ttl
        },
        "aqi_cache": {
            "size": len(aqi_cache),
            "maxsize": aqi_cache.maxsize,
            "ttl": aqi_cache.ttl
        }
    }
