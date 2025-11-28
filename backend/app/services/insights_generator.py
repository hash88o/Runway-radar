"""Business insights generation service."""
from decimal import Decimal
from typing import Any
from app.services.analytics_engine import AnalyticsEngine


class InsightsGenerator:
    """Generate actionable business insights."""
    
    @staticmethod
    async def generate_insights(
        store_id: str,
        start_date: Any = None,
        end_date: Any = None
    ) -> list[dict[str, Any]]:
        """Generate actionable business insights.
        
        Args:
            store_id: Store ID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of insight dictionaries
        """
        insights = []
        
        try:
            # Get analytics data
            summary = await AnalyticsEngine.get_summary(store_id, start_date, end_date)
            top_items = await AnalyticsEngine.get_top_items(store_id, limit=50, start_date=start_date, end_date=end_date)
            categories = await AnalyticsEngine.get_category_breakdown(store_id, start_date, end_date)
            
            # Check profit margin
            profit_margin = summary.get("profit_margin")
            if profit_margin:
                margin_value = float(profit_margin)
                if margin_value < 10:
                    insights.append({
                        "type": "warning",
                        "title": "Low Profit Margin",
                        "message": f"Your profit margin is {margin_value:.2f}%, which is below recommended levels. Consider reviewing your pricing strategy.",
                        "priority": "high"
                    })
                elif margin_value > 30:
                    insights.append({
                        "type": "success",
                        "title": "Excellent Profit Margin",
                        "message": f"Your profit margin is {margin_value:.2f}%, which is excellent!",
                        "priority": "low"
                    })
            
            # Identify items to advertise (high margin, low sales)
            high_margin_items = [
                item for item in top_items
                if item.get("profit_margin") and float(item["profit_margin"]) > 30
            ]
            
            if high_margin_items:
                insights.append({
                    "type": "info",
                    "title": "High Margin Items",
                    "message": f"Consider promoting these high-margin items: {', '.join([item['item_name'] for item in high_margin_items[:5]])}",
                    "priority": "medium"
                })
            
            # Identify negative margin items
            negative_margin_items = [
                item for item in top_items
                if item.get("profit_margin") and float(item["profit_margin"]) < 0
            ]
            
            if negative_margin_items:
                insights.append({
                    "type": "warning",
                    "title": "Items with Negative Margin",
                    "message": f"These items are selling at a loss: {', '.join([item['item_name'] for item in negative_margin_items])}. Consider discontinuing or adjusting prices.",
                    "priority": "high"
                })
            
            # Category insights
            if categories:
                best_category = max(categories, key=lambda c: float(c.get("total_revenue", "0")))
                insights.append({
                    "type": "info",
                    "title": "Top Performing Category",
                    "message": f"{best_category['category']} is your top revenue generator with ${float(best_category['total_revenue']):,.2f} in revenue.",
                    "priority": "low"
                })
            
            return insights
            
        except Exception as e:
            return [{
                "type": "error",
                "title": "Error Generating Insights",
                "message": f"Failed to generate insights: {str(e)}",
                "priority": "low"
            }]
