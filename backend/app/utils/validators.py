"""Input validation utilities."""
import re
from decimal import Decimal, InvalidOperation
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, field_validator


def validate_email(email: str) -> bool:
    """Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_decimal(value: Any, min_value: Optional[Decimal] = None, 
                    max_value: Optional[Decimal] = None) -> Decimal:
    """Validate and convert value to Decimal.
    
    Args:
        value: Value to convert to Decimal
        min_value: Minimum allowed value
        max_value: Maximum allowed value
        
    Returns:
        Decimal value
        
    Raises:
        ValueError: If value cannot be converted or is out of range
    """
    try:
        if isinstance(value, str):
            value = value.replace(",", "").strip()
        decimal_value = Decimal(str(value))
        
        if min_value is not None and decimal_value < min_value:
            raise ValueError(f"Value {decimal_value} is below minimum {min_value}")
        
        if max_value is not None and decimal_value > max_value:
            raise ValueError(f"Value {decimal_value} is above maximum {max_value}")
        
        return decimal_value
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid decimal value: {value}") from e


def validate_date(date_string: str, formats: Optional[list[str]] = None) -> datetime:
    """Validate and parse date string.
    
    Args:
        date_string: Date string to parse
        formats: List of date formats to try. Defaults to common formats.
        
    Returns:
        Parsed datetime object (timezone-aware, UTC)
        
    Raises:
        ValueError: If date cannot be parsed
    """
    from dateutil import parser as date_parser
    
    if formats is None:
        formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S",
            "%m/%d/%Y %H:%M:%S",
        ]
    
    # Try specific formats first
    for fmt in formats:
        try:
            dt = datetime.strptime(date_string.strip(), fmt)
            # Make timezone-aware in UTC
            from datetime import timezone
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    
    # Fallback to dateutil parser
    try:
        dt = date_parser.parse(date_string)
        if dt.tzinfo is None:
            from datetime import timezone
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (ValueError, TypeError) as e:
        raise ValueError(f"Unable to parse date: {date_string}") from e


def validate_store_id(store_id: str) -> bool:
    """Validate store ID format.
    
    Args:
        store_id: Store ID to validate
        
    Returns:
        True if valid format
    """
    if not store_id or not isinstance(store_id, str):
        return False
    
    # Allow alphanumeric and hyphens/underscores
    pattern = r"^[a-zA-Z0-9_-]+$"
    return bool(re.match(pattern, store_id)) and len(store_id) <= 100


def sanitize_item_name(item_name: str) -> str:
    """Sanitize and normalize item name.
    
    Args:
        item_name: Item name to sanitize
        
    Returns:
        Normalized item name
    """
    if not item_name:
        return ""
    
    # Remove extra whitespace
    item_name = " ".join(item_name.split())
    
    # Remove leading/trailing whitespace
    item_name = item_name.strip()
    
    return item_name
