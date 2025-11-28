"""Transaction data models."""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from bson import ObjectId
from pydantic import BaseModel, Field, field_validator


class Transaction(BaseModel):
    """Transaction model."""
    
    id: Optional[str] = Field(None, alias="_id")
    store_id: str
    date: datetime
    item_name: str
    item_name_normalized: str
    category: str
    quantity: Decimal
    unit_price: Decimal
    cost_price: Decimal
    revenue: Decimal
    cost: Decimal
    profit: Decimal
    profit_margin: Optional[Decimal] = None
    transaction_type: str = "sale"  # sale, return, refund, writeoff
    supplier: Optional[str] = None
    currency: str = "USD"
    upload_batch_id: Optional[str] = None
    is_duplicate: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now())
    created_by: Optional[str] = None
    updated_at: Optional[datetime] = None
    version: int = 1
    
    @field_validator("transaction_type")
    @classmethod
    def validate_transaction_type(cls, v: str) -> str:
        """Validate transaction type."""
        allowed = ["sale", "return", "refund", "writeoff"]
        if v not in allowed:
            raise ValueError(f"transaction_type must be one of {allowed}")
        return v
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
