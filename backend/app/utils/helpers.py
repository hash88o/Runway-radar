"""General helper utilities."""
from typing import Any
import uuid


def generate_id() -> str:
    """Generate a unique ID.
    
    Returns:
        UUID string
    """
    return str(uuid.uuid4())


def format_currency(amount: Any, currency: str = "USD") -> str:
    """Format amount as currency.
    
    Args:
        amount: Amount to format
        currency: Currency code
        
    Returns:
        Formatted currency string
    """
    try:
        amount_float = float(amount)
        return f"${amount_float:,.2f}"
    except (ValueError, TypeError):
        return "N/A"
