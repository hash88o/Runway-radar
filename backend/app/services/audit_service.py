"""Audit service for tracking all data changes."""
from datetime import datetime
from typing import Optional, Any
from fastapi import Request

from app.database.mongodb import get_database
from app.utils.logger import logger


class AuditService:
    """Service for creating audit logs."""
    
    @staticmethod
    async def log_action(
        store_id: str,
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        changes: Optional[dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request: Optional[Request] = None
    ) -> None:
        """Log an action to audit trail.
        
        Args:
            store_id: Store ID
            action: Action type (upload, delete, update, create)
            resource_type: Type of resource (transaction, batch, store)
            resource_id: Optional resource ID
            changes: Optional changes dictionary
            user_id: Optional user ID
            request: Optional FastAPI request for extracting IP/user agent
        """
        try:
            db = await get_database()
            audit_collection = db.audit_logs
            
            # Extract IP and user agent from request
            ip_address = None
            user_agent = None
            
            if request:
                # Get client IP
                forwarded_for = request.headers.get("X-Forwarded-For")
                if forwarded_for:
                    ip_address = forwarded_for.split(",")[0].strip()
                elif request.client:
                    ip_address = request.client.host
                
                user_agent = request.headers.get("User-Agent")
            
            audit_log = {
                "store_id": store_id,
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "changes": changes or {},
                "timestamp": datetime.utcnow(),
                "ip_address": ip_address,
                "user_agent": user_agent
            }
            
            await audit_collection.insert_one(audit_log)
            
        except Exception as e:
            # Don't fail the main operation if audit logging fails
            logger.error(f"Failed to create audit log: {e}")
