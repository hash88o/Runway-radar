"""Store/tenant models."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Store(BaseModel):
    """Store model."""
    
    id: Optional[str] = Field(None, alias="_id")
    store_id: str
    name: str
    address: Optional[str] = None
    timezone: str = "UTC"
    currency: str = "USD"
    fiscal_year_start: Optional[str] = None  # MM-DD format
    week_start_day: str = "Monday"  # Sunday or Monday
    created_at: datetime = Field(default_factory=lambda: datetime.now())
    
    class Config:
        populate_by_name = True
