"""Analytics API endpoints."""
from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends, Query
from datetime import datetime

from app.services.analytics_engine import AnalyticsEngine
from app.services.insights_generator import InsightsGenerator
from app.middleware.tenant_isolation import require_store_id
from app.utils.validators import validate_date


router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/summary")
async def get_summary(
    store_id: str = Depends(require_store_id),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """Get overall summary statistics.
    
    Args:
        store_id: Store ID from middleware
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        Summary statistics
    """
    start_dt = None
    end_dt = None
    
    if start_date:
        try:
            start_dt = validate_date(start_date)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid start_date: {str(e)}"
            )
    
    if end_date:
        try:
            end_dt = validate_date(end_date)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid end_date: {str(e)}"
            )
    
    return await AnalyticsEngine.get_summary(store_id, start_dt, end_dt)


@router.get("/top-items")
async def get_top_items(
    store_id: str = Depends(require_store_id),
    limit: int = Query(10, ge=1, le=100),
    sort_by: str = Query("revenue", regex="^(revenue|quantity|profit)$"),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """Get top selling items.
    
    Args:
        store_id: Store ID from middleware
        limit: Number of items to return
        sort_by: Sort field (revenue, quantity, profit)
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        List of top items
    """
    start_dt = None
    end_dt = None
    
    if start_date:
        try:
            start_dt = validate_date(start_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format. Use YYYY-MM-DD"
            )
    
    if end_date:
        try:
            end_dt = validate_date(end_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format. Use YYYY-MM-DD"
            )
    
    return await AnalyticsEngine.get_top_items(
        store_id, limit, sort_by, start_dt, end_dt
    )


@router.get("/categories")
async def get_category_breakdown(
    store_id: str = Depends(require_store_id),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """Get category-wise breakdown.
    
    Args:
        store_id: Store ID from middleware
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        Category breakdown
    """
    start_dt = None
    end_dt = None
    
    if start_date:
        try:
            start_dt = validate_date(start_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format. Use YYYY-MM-DD"
            )
    
    if end_date:
        try:
            end_dt = validate_date(end_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format. Use YYYY-MM-DD"
            )
    
    return await AnalyticsEngine.get_category_breakdown(
        store_id, start_dt, end_dt
    )


@router.get("/profit-loss")
async def get_profit_loss(
    store_id: str = Depends(require_store_id),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    group_by: str = Query("day", regex="^(day|week|month)$")
):
    """Get profit/loss statement over time.
    
    Args:
        store_id: Store ID from middleware
        start_date: Optional start date filter
        end_date: Optional end date filter
        group_by: Grouping period (day, week, month)
        
    Returns:
        P&L time series data
    """
    start_dt = None
    end_dt = None
    
    if start_date:
        try:
            start_dt = validate_date(start_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format. Use YYYY-MM-DD"
            )
    
    if end_date:
        try:
            end_dt = validate_date(end_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format. Use YYYY-MM-DD"
            )
    
    return await AnalyticsEngine.get_profit_loss(
        store_id, start_dt, end_dt, group_by
    )


@router.get("/insights")
async def get_insights(
    store_id: str = Depends(require_store_id),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None)
):
    """Get actionable business insights.
    
    Args:
        store_id: Store ID from middleware
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        List of business insights
    """
    start_dt = None
    end_dt = None
    
    if start_date:
        try:
            start_dt = validate_date(start_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format. Use YYYY-MM-DD"
            )
    
    if end_date:
        try:
            end_dt = validate_date(end_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format. Use YYYY-MM-DD"
            )
    
    return await InsightsGenerator.generate_insights(
        store_id, start_dt, end_dt
    )
