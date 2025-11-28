"""Decimal utilities for safe financial calculations."""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from typing import Optional


def safe_decimal(value: Any, default: Decimal = Decimal("0")) -> Decimal:
    """Safely convert value to Decimal.
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
        
    Returns:
        Decimal value
    """
    if value is None:
        return default
    
    if isinstance(value, Decimal):
        return value
    
    try:
        if isinstance(value, str):
            value = value.replace(",", "").strip()
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return default


def safe_divide(numerator: Decimal, denominator: Decimal, 
                default: Optional[Decimal] = None) -> Optional[Decimal]:
    """Safely divide two decimals, handling zero division.
    
    Args:
        numerator: Numerator
        denominator: Denominator
        default: Default value if denominator is zero
        
    Returns:
        Result of division or default
    """
    if denominator == 0:
        return default
    
    try:
        return numerator / denominator
    except (InvalidOperation, ZeroDivisionError):
        return default


def calculate_profit_margin(revenue: Decimal, cost: Decimal) -> Optional[Decimal]:
    """Calculate profit margin percentage.
    
    Args:
        revenue: Total revenue
        cost: Total cost
        
    Returns:
        Profit margin as percentage or None if revenue is zero
    """
    profit = revenue - cost
    margin = safe_divide(profit, revenue)
    
    if margin is None:
        return None
    
    # Convert to percentage
    return margin * Decimal("100")


def round_decimal(value: Decimal, places: int = 2) -> Decimal:
    """Round decimal to specified places.
    
    Args:
        value: Decimal to round
        places: Number of decimal places
        
    Returns:
        Rounded decimal
    """
    quantize_value = Decimal("1") / (Decimal("10") ** places)
    return value.quantize(quantize_value, rounding=ROUND_HALF_UP)
