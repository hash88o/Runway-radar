"""Tenant isolation middleware to enforce data separation."""
from typing import Optional
from fastapi import Request, HTTPException, status

from app.middleware.auth import get_current_user_optional


async def get_store_id_from_request(request: Request) -> Optional[str]:
    """Extract store_id from request (query param, header, or user token).
    
    Args:
        request: FastAPI request object
        
    Returns:
        Store ID or None
    """
    # Try query parameter first
    store_id = request.query_params.get("store_id")
    if store_id:
        return store_id
    
    # Try header
    store_id = request.headers.get("X-Store-ID")
    if store_id:
        return store_id
    
    # Try from authenticated user (via header)
    # Note: get_current_user_optional requires credentials, not request
    # For now, we rely on headers/query params for store_id
    
    return None


async def require_store_id(request: Request) -> str:
    """Require store_id to be present in request.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Store ID
        
    Raises:
        HTTPException: If store_id is not found
    """
    store_id = await get_store_id_from_request(request)
    
    if not store_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="store_id is required",
        )
    
    from app.utils.validators import validate_store_id
    if not validate_store_id(store_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid store_id format",
        )
    
    return store_id


def add_store_filter(query: dict, store_id: str) -> dict:
    """Add store_id filter to MongoDB query.
    
    Args:
        query: Existing MongoDB query
        store_id: Store ID to filter by
        
    Returns:
        Query with store_id filter added
    """
    query["store_id"] = store_id
    return query


def validate_store_access(store_id: str, user_store_id: Optional[str]) -> bool:
    """Validate that user has access to the store.
    
    Args:
        store_id: Store ID being accessed
        user_store_id: Store ID from user token
        
    Returns:
        True if access is allowed
    """
    # If user has a store_id, they can only access that store
    if user_store_id:
        return store_id == user_store_id
    
    # Otherwise, allow access (for system/admin operations)
    return True
