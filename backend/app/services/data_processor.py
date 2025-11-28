"""Data processing and validation with edge case handling."""
from decimal import Decimal
from datetime import datetime
from typing import Any, Optional
from app.utils.decimal_utils import safe_decimal, calculate_profit_margin, round_decimal
from app.utils.validators import (
    validate_decimal, validate_date, sanitize_item_name
)
from app.services.deduplication import normalize_item_name, generate_transaction_hash


class DataProcessor:
    """Process and validate transaction data."""
    
    def __init__(self):
        self.errors: list[dict[str, Any]] = []
    
    def validate_and_process_transaction(
        self,
        row_data: dict[str, Any],
        store_id: str,
        upload_batch_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Optional[dict[str, Any]]:
        """Validate and process a single transaction row.
        
        Args:
            row_data: Raw transaction data from file
            store_id: Store ID
            upload_batch_id: Upload batch ID
            user_id: User ID who uploaded
            
        Returns:
            Processed transaction dict or None if validation fails
        """
        self.errors = []
        
        try:
            # Extract and validate date
            date_str = row_data.get("date") or row_data.get("transaction_date")
            if not date_str:
                self.errors.append({"field": "date", "error": "Date is required"})
                return None
            
            date = validate_date(str(date_str))
            
            # Extract and validate item name
            item_name = row_data.get("item_name") or row_data.get("item") or row_data.get("product")
            if not item_name:
                self.errors.append({"field": "item_name", "error": "Item name is required"})
                return None
            
            item_name = sanitize_item_name(str(item_name))
            item_name_normalized = normalize_item_name(item_name)
            
            # Extract category
            category = str(row_data.get("category", "Uncategorized")).strip()
            if not category:
                category = "Uncategorized"
            
            # Extract and validate quantity (can be negative for returns)
            quantity_str = row_data.get("quantity") or row_data.get("qty")
            if quantity_str is None:
                self.errors.append({"field": "quantity", "error": "Quantity is required"})
                return None
            
            quantity = safe_decimal(quantity_str)
            if quantity == 0:
                self.errors.append({"field": "quantity", "error": "Quantity cannot be zero"})
                return None
            
            # Determine transaction type based on quantity
            transaction_type = "sale"
            if quantity < 0:
                transaction_type = "return"
            
            # Extract and validate prices
            unit_price_str = row_data.get("unit_price") or row_data.get("price") or row_data.get("selling_price")
            if unit_price_str is None:
                self.errors.append({"field": "unit_price", "error": "Unit price is required"})
                return None
            
            unit_price = safe_decimal(unit_price_str)
            if unit_price < 0:
                self.errors.append({
                    "field": "unit_price",
                    "error": "Unit price cannot be negative"
                })
            
            cost_price_str = row_data.get("cost_price") or row_data.get("cost") or row_data.get("purchase_price")
            cost_price = safe_decimal(cost_price_str, Decimal("0"))
            
            # Calculate revenue, cost, profit
            revenue = quantity * unit_price
            cost = abs(quantity) * cost_price  # Always use absolute quantity for cost
            profit = revenue - cost
            
            # Calculate profit margin (skip if revenue is zero)
            profit_margin = None
            if revenue != 0:
                profit_margin = calculate_profit_margin(revenue, cost)
                if profit_margin is not None:
                    profit_margin = round_decimal(profit_margin, 2)
            
            # Handle special cases
            if unit_price == 0 and cost_price > 0:
                transaction_type = "writeoff"
            
            if unit_price == 0 and cost_price == 0:
                # Free item - might be a sample or error
                self.errors.append({
                    "field": "prices",
                    "error": "Both unit_price and cost_price are zero"
                })
            
            # Extract other fields
            supplier = str(row_data.get("supplier", "")).strip() or None
            currency = str(row_data.get("currency", "USD")).strip().upper()
            
            # Generate hash for duplicate detection
            transaction_hash = generate_transaction_hash(
                date, item_name, quantity, unit_price, store_id
            )
            
            # Build transaction document
            transaction = {
                "store_id": store_id,
                "date": date,
                "item_name": item_name,
                "item_name_normalized": item_name_normalized,
                "category": category,
                "quantity": quantity,
                "unit_price": round_decimal(unit_price, 2),
                "cost_price": round_decimal(cost_price, 2),
                "revenue": round_decimal(revenue, 2),
                "cost": round_decimal(cost, 2),
                "profit": round_decimal(profit, 2),
                "profit_margin": profit_margin,
                "transaction_type": transaction_type,
                "supplier": supplier,
                "currency": currency,
                "upload_batch_id": upload_batch_id,
                "is_duplicate": False,  # Will be set during deduplication
                "transaction_hash": transaction_hash,
                "created_at": datetime.utcnow(),
                "created_by": user_id,
                "version": 1
            }
            
            return transaction
            
        except Exception as e:
            self.errors.append({
                "field": "general",
                "error": f"Processing error: {str(e)}"
            })
            return None
    
    def get_errors(self) -> list[dict[str, Any]]:
        """Get validation errors.
        
        Returns:
            List of error dictionaries
        """
        return self.errors
