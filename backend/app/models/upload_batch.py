"""Upload batch tracking models."""
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class UploadBatch(BaseModel):
    """Upload batch tracking model."""
    
    id: Optional[str] = Field(None, alias="_id")
    store_id: str
    filename: str
    file_type: str
    status: str = "processing"  # processing, completed, failed
    rows_processed: int = 0
    rows_successful: int = 0
    rows_failed: int = 0
    duplicates_found: int = 0
    errors: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now())
    completed_at: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
