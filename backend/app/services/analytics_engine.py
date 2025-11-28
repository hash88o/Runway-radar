"""Analytics engine with edge case handling."""
from decimal import Decimal
from datetime import datetime, timedelta
from typing import Optional, Any
from collections import defaultdict
from pymongo import DESCENDING

from app.utils.decimal_utils import safe_divide, round_decimal
from app.database.mongodb import get_database


class AnalyticsEngine:
    """Analytics calculation engine."""
    
    @staticmethod
    async def get_summary(
        store_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict[str, Any]:
        """Get overall summary statistics.
        
        Args:
            store_id: Store ID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Summary statistics
        """
        db = await get_database()
        collection = db.transactions
        
        # Build query
        query = {"store_id": store_id}
        
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            query["date"] = date_filter
        
        # Aggregate statistics
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": None,
                    "total_revenue": {"$sum": "$revenue"},
                    "total_cost": {"$sum": "$cost"},
                    "total_profit": {"$sum": "$profit"},
                    "total_transactions": {"$sum": 1},
                    "total_items_sold": {"$sum": {"$abs": "$quantity"}}
                }
            }
        ]
        
        result = await collection.aggregate(pipeline).to_list(1)
        
        if not result:
            return {
                "total_revenue": "0",
                "total_cost": "0",
                "total_profit": "0",
                "total_transactions": 0,
                "total_items_sold": "0",
                "profit_margin": None,
                "period_start": start_date.isoformat() if start_date else None,
                "period_end": end_date.isoformat() if end_date else None
            }
        
        data = result[0]
        total_revenue = Decimal(str(data.get("total_revenue", 0)))
        total_cost = Decimal(str(data.get("total_cost", 0)))
        total_profit = Decimal(str(data.get("total_profit", 0)))
        
        # Calculate profit margin with safe division
        profit_margin = calculate_profit_margin(total_revenue, total_cost)
        if profit_margin is not None:
            profit_margin = round_decimal(profit_margin, 2)
        
        return {
            "total_revenue": str(round_decimal(total_revenue, 2)),
            "total_cost": str(round_decimal(total_cost, 2)),
            "total_profit": str(round_decimal(total_profit, 2)),
            "total_transactions": data.get("total_transactions", 0),
            "total_items_sold": str(round_decimal(Decimal(str(data.get("total_items_sold", 0))), 2)),
            "profit_margin": str(profit_margin) if profit_margin is not None else None,
            "period_start": start_date.isoformat() if start_date else None,
            "period_end": end_date.isoformat() if end_date else None
        }
    
    @staticmethod
    async def get_top_items(
        store_id: str,
        limit: int = 10,
        sort_by: str = "revenue",  # revenue, quantity, profit
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> list[dict[str, Any]]:
        """Get top selling items.
        
        Args:
            store_id: Store ID
            limit: Number of items to return
            sort_by: Sort field (revenue, quantity, profit)
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of top items
        """
        db = await get_database()
        collection = db.transactions
        
        # Build query
        query = {"store_id": store_id}
        
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            query["date"] = date_filter
        
        # Determine sort field
        sort_fields = {
            "revenue": "$revenue",
            "quantity": "$quantity",
            "profit": "$profit"
        }
        group_field = sort_fields.get(sort_by, "$revenue")
        
        # Aggregate by item
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": {
                        "item_name": "$item_name",
                        "category": "$category"
                    },
                    "total_revenue": {"$sum": "$revenue"},
                    "total_quantity": {"$sum": {"$abs": "$quantity"}},
                    "total_profit": {"$sum": "$profit"},
                    "avg_unit_price": {"$avg": "$unit_price"}
                }
            },
            {"$sort": {f"total_{sort_by}": DESCENDING}},
            {"$limit": limit}
        ]
        
        results = await collection.aggregate(pipeline).to_list(limit)
        
        items = []
        for item in results:
            total_revenue = Decimal(str(item["total_revenue"]))
            total_cost = total_revenue - Decimal(str(item["total_profit"]))
            
            # Calculate profit margin with safe division
            profit_margin = calculate_profit_margin(total_revenue, total_cost)
            
            items.append({
                "item_name": item["_id"]["item_name"],
                "category": item["_id"]["category"],
                "total_revenue": str(round_decimal(total_revenue, 2)),
                "total_quantity": str(round_decimal(Decimal(str(item["total_quantity"])), 2)),
                "total_profit": str(round_decimal(Decimal(str(item["total_profit"])), 2)),
                "profit_margin": str(round_decimal(profit_margin, 2)) if profit_margin else None,
                "avg_unit_price": str(round_decimal(Decimal(str(item["avg_unit_price"])), 2))
            })
        
        return items
    
    @staticmethod
    async def get_category_breakdown(
        store_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> list[dict[str, Any]]:
        """Get category-wise breakdown.
        
        Args:
            store_id: Store ID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Category breakdown list
        """
        db = await get_database()
        collection = db.transactions
        
        # Build query
        query = {"store_id": store_id}
        
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            query["date"] = date_filter
        
        # Aggregate by category
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": "$category",
                    "total_revenue": {"$sum": "$revenue"},
                    "total_cost": {"$sum": "$cost"},
                    "total_profit": {"$sum": "$profit"},
                    "total_transactions": {"$sum": 1}
                }
            },
            {"$sort": {"total_revenue": DESCENDING}}
        ]
        
        results = await collection.aggregate(pipeline).to_list(None)
        
        categories = []
        for cat in results:
            total_revenue = Decimal(str(cat["total_revenue"]))
            total_cost = Decimal(str(cat["total_cost"]))
            
            # Calculate profit margin with safe division
            profit_margin = calculate_profit_margin(total_revenue, total_cost)
            
            categories.append({
                "category": cat["_id"] or "Uncategorized",
                "total_revenue": str(round_decimal(total_revenue, 2)),
                "total_cost": str(round_decimal(total_cost, 2)),
                "total_profit": str(round_decimal(Decimal(str(cat["total_profit"])), 2)),
                "profit_margin": str(round_decimal(profit_margin, 2)) if profit_margin else None,
                "total_transactions": cat["total_transactions"]
            })
        
        return categories
    
    @staticmethod
    async def get_profit_loss(
        store_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        group_by: str = "day"  # day, week, month
    ) -> list[dict[str, Any]]:
        """Get profit/loss statement over time.
        
        Args:
            store_id: Store ID
            start_date: Optional start date filter
            end_date: Optional end date filter
            group_by: Grouping period (day, week, month)
            
        Returns:
            P&L time series data
        """
        db = await get_database()
        collection = db.transactions
        
        # Build query
        query = {"store_id": store_id}
        
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            query["date"] = date_filter
        
        # Determine date format string
        date_formats = {
            "day": {"$dateToString": {"format": "%Y-%m-%d", "date": "$date"}},
            "week": {"$dateToString": {"format": "%Y-W%V", "date": "$date"}},
            "month": {"$dateToString": {"format": "%Y-%m", "date": "$date"}}
        }
        date_format = date_formats.get(group_by, date_formats["day"])
        
        # Aggregate by period
        pipeline = [
            {"$match": query},
            {
                "$group": {
                    "_id": date_format,
                    "revenue": {"$sum": "$revenue"},
                    "cost": {"$sum": "$cost"},
                    "profit": {"$sum": "$profit"}
                }
            },
            {"$sort": {"_id": 1}}
        ]
        
        results = await collection.aggregate(pipeline).to_list(None)
        
        pl_data = []
        for period in results:
            revenue = Decimal(str(period["revenue"]))
            cost = Decimal(str(period["cost"]))
            profit = Decimal(str(period["profit"]))
            
            # Calculate profit margin with safe division
            profit_margin = calculate_profit_margin(revenue, cost)
            
            pl_data.append({
                "period": period["_id"],
                "revenue": str(round_decimal(revenue, 2)),
                "cost": str(round_decimal(cost, 2)),
                "profit": str(round_decimal(profit, 2)),
                "profit_margin": str(round_decimal(profit_margin, 2)) if profit_margin else None
            })
        
        return pl_data


def calculate_profit_margin(revenue: Decimal, cost: Decimal) -> Optional[Decimal]:
    """Calculate profit margin percentage with safe division.
    
    Args:
        revenue: Total revenue
        cost: Total cost
        
    Returns:
        Profit margin as percentage or None
    """
    profit = revenue - cost
    margin = safe_divide(profit, revenue)
    
    if margin is None:
        return None
    
    # Convert to percentage
    return margin * Decimal("100")
