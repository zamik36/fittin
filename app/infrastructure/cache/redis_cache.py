"""
Redis caching service for performance optimization.
Implements Cache-Aside pattern.
"""
import json
from typing import Optional, Any
from functools import wraps
import redis.asyncio as redis

from app.core.config import settings


class CacheService:
    """Redis cache service with decorator support."""
    
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        try:
            self.redis = await redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
        except Exception as e:
            print(f"Redis connection error: {e}")
            self.redis = None
    
    async def close(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.aclose()
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self.redis:
            return None
        
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
        except Exception as e:
            print(f"Cache get error: {e}")
        
        return None
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = settings.cache_ttl_medium
    ) -> bool:
        """Set value in cache with TTL."""
        if not self.redis:
            return False
        
        try:
            serialized = json.dumps(value, default=str)
            await self.redis.setex(key, ttl, serialized)
            return True
        except Exception as e:
            print(f"Cache set error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        if not self.redis:
            return False
        
        try:
            await self.redis.delete(key)
            return True
        except Exception as e:
            print(f"Cache delete error: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern."""
        if not self.redis:
            return 0
        
        try:
            keys = []
            async for key in self.redis.scan_iter(match=pattern):
                keys.append(key)
            
            if keys:
                return await self.redis.delete(*keys)
            return 0
        except Exception as e:
            print(f"Cache delete pattern error: {e}")
            return 0
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        if not self.redis:
            return False
        
        try:
            return await self.redis.exists(key) > 0
        except Exception:
            return False
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment counter."""
        if not self.redis:
            return 0
        
        try:
            return await self.redis.incrby(key, amount)
        except Exception:
            return 0
    
    async def get_or_set(
        self,
        key: str,
        factory_func,
        ttl: int = settings.cache_ttl_medium
    ) -> Any:
        """Get from cache or set using factory function."""
        cached_value = await self.get(key)
        if cached_value is not None:
            return cached_value
        
        if callable(factory_func):
            value = await factory_func() if hasattr(factory_func, '__await__') else factory_func()
        else:
            value = factory_func
        
        await self.set(key, value, ttl)
        return value


cache_service = CacheService()


def cached(key_prefix: str, ttl: int = settings.cache_ttl_medium):
    """
    Decorator for caching function results.
    
    Usage:
        @cached("product", ttl=3600)
        async def get_product(product_id: int):
            ...
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            key_parts = [key_prefix, func.__name__]
            
            for arg in args:
                if isinstance(arg, (int, str)):
                    key_parts.append(str(arg))
            
            for k, v in sorted(kwargs.items()):
                if isinstance(v, (int, str, bool)):
                    key_parts.append(f"{k}:{v}")
            
            cache_key = ":".join(key_parts)
            
            cached_result = await cache_service.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            result = await func(*args, **kwargs)
            
            await cache_service.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    return decorator