"""Audit trail models."""
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class AuditLog(BaseModel):
    """Audit log model for tracking all data changes."""
    
    id: Optional[str] = Field(None, alias="_id")
    store_id: str
    user_id: Optional[str] = None
    action: str  # upload, delete, update, create
    resource_type: str  # transaction, batch, store
    resource_id: Optional[str] = None
    changes: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.utcnow())
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    class Config:
        populate_by_name = True
