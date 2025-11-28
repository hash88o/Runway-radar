"""Rate limiting middleware."""
import time
from collections import defaultdict
from typing import Optional
from fastapi import Request, HTTPException, status

from app.config import settings


class RateLimiter:
    """Simple in-memory rate limiter (use Redis in production)."""
    
    def __init__(self):
        self.requests: dict[str, list[float]] = defaultdict(list)
    
    def is_allowed(
        self, 
        key: str, 
        max_requests: int, 
        window_seconds: int = 60
    ) -> tuple[bool, Optional[int]]:
        """Check if request is allowed under rate limit.
        
        Args:
            key: Unique identifier (e.g., user_id or IP)
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds
            
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        now = time.time()
        
        # Clean old requests outside window
        self.requests[key] = [
            req_time 
            for req_time in self.requests[key] 
            if now - req_time < window_seconds
        ]
        
        # Check if limit exceeded
        if len(self.requests[key]) >= max_requests:
            return False, 0
        
        # Add current request
        self.requests[key].append(now)
        
        remaining = max_requests - len(self.requests[key])
        return True, remaining


# Global rate limiter instance
rate_limiter = RateLimiter()


def get_client_identifier(request: Request) -> str:
    """Get unique identifier for rate limiting.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Client identifier string
    """
    # Try to get user ID from token first
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take first IP in chain
        client_ip = forwarded_for.split(",")[0].strip()
    else:
        client_ip = request.client.host if request.client else "unknown"
    
    return f"ip:{client_ip}"


async def rate_limit_middleware(
    request: Request,
    max_requests: Optional[int] = None,
    window_seconds: int = 60
) -> None:
    """Rate limiting middleware.
    
    Args:
        request: FastAPI request object
        max_requests: Maximum requests per window
        window_seconds: Time window in seconds
        
    Raises:
        HTTPException: If rate limit exceeded
    """
    if max_requests is None:
        max_requests = settings.rate_limit_per_minute
    
    client_id = get_client_identifier(request)
    is_allowed, remaining = rate_limiter.is_allowed(
        client_id, max_requests, window_seconds
    )
    
    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={"X-RateLimit-Remaining": "0"},
        )
    
    # Add rate limit headers
    request.state.rate_limit_remaining = remaining
