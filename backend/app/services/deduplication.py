"""Duplicate transaction detection."""
import hashlib
from decimal import Decimal
from datetime import datetime
from typing import Optional
from difflib import SequenceMatcher


def normalize_item_name(item_name: str) -> str:
    """Normalize item name for comparison.
    
    Args:
        item_name: Item name to normalize
        
    Returns:
        Normalized item name (lowercase, trimmed)
    """
    return item_name.lower().strip()


def calculate_similarity(str1: str, str2: str) -> float:
    """Calculate similarity ratio between two strings.
    
    Args:
        str1: First string
        str2: Second string
        
    Returns:
        Similarity ratio (0.0 to 1.0)
    """
    return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()


def generate_transaction_hash(
    date: datetime,
    item_name: str,
    quantity: Decimal,
    unit_price: Decimal,
    store_id: str
) -> str:
    """Generate hash for duplicate detection.
    
    Args:
        date: Transaction date
        item_name: Item name
        quantity: Quantity
        unit_price: Unit price
        store_id: Store ID
        
    Returns:
        Hash string
    """
    # Normalize date to day (ignore time)
    date_str = date.strftime("%Y-%m-%d")
    
    # Normalize item name
    normalized_item = normalize_item_name(item_name)
    
    # Round prices and quantities for comparison
    qty_str = str(quantity.quantize(Decimal("0.01")))
    price_str = str(unit_price.quantize(Decimal("0.01")))
    
    # Create hash string
    hash_string = f"{store_id}:{date_str}:{normalized_item}:{qty_str}:{price_str}"
    
    return hashlib.md5(hash_string.encode()).hexdigest()


def is_duplicate_transaction(
    existing_hash: str,
    new_hash: str,
    similarity_threshold: float = 1.0
) -> bool:
    """Check if transaction is duplicate based on hash.
    
    Args:
        existing_hash: Hash of existing transaction
        new_hash: Hash of new transaction
        similarity_threshold: Threshold for similarity (1.0 = exact match)
        
    Returns:
        True if duplicate
    """
    return existing_hash == new_hash


def find_similar_items(
    item_name: str,
    existing_items: list[str],
    threshold: float = 0.85
) -> list[tuple[str, float]]:
    """Find similar item names using fuzzy matching.
    
    Args:
        item_name: Item name to match
        existing_items: List of existing item names
        threshold: Similarity threshold (0.0 to 1.0)
        
    Returns:
        List of tuples (item_name, similarity_score) above threshold
    """
    normalized_target = normalize_item_name(item_name)
    
    similar = []
    for existing in existing_items:
        similarity = calculate_similarity(normalized_target, existing)
        if similarity >= threshold:
            similar.append((existing, similarity))
    
    # Sort by similarity (highest first)
    similar.sort(key=lambda x: x[1], reverse=True)
    
    return similar
