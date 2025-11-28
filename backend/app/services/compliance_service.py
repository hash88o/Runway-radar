"""Compliance and data retention service."""
from datetime import datetime, timedelta
from typing import Optional, Any
from app.database.mongodb import get_database
from app.utils.logger import logger


class ComplianceService:
    """Service for GDPR compliance and data retention."""
    
    @staticmethod
    async def delete_store_data(store_id: str) -> dict[str, Any]:
        """Delete all data for a store (GDPR right to deletion).
        
        Args:
            store_id: Store ID
            
        Returns:
            Deletion summary
        """
        db = await get_database()
        result = {
            "store_id": store_id,
            "transactions_deleted": 0,
            "batches_deleted": 0,
            "audit_logs_deleted": 0,
            "deleted_at": datetime.utcnow()
        }
        
        try:
            # Delete transactions
            tx_result = await db.transactions.delete_many({"store_id": store_id})
            result["transactions_deleted"] = tx_result.deleted_count
            
            # Delete upload batches
            batch_result = await db.upload_batches.delete_many({"store_id": store_id})
            result["batches_deleted"] = batch_result.deleted_count
            
            # Archive audit logs instead of deleting (for compliance)
            # Mark as anonymized instead
            await db.audit_logs.update_many(
                {"store_id": store_id},
                {
                    "$set": {
                        "anonymized": True,
                        "anonymized_at": datetime.utcnow()
                    }
                }
            )
            
            logger.info(f"Data deleted for store: {store_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error deleting store data: {e}")
            raise
    
    @staticmethod
    async def archive_old_data(retention_days: int = 730) -> dict[str, Any]:
        """Archive data older than retention period.
        
        Args:
            retention_days: Number of days to retain data (default 2 years)
            
        Returns:
            Archival summary
        """
        db = await get_database()
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        result = {
            "archived_transactions": 0,
            "archived_at": datetime.utcnow()
        }
        
        try:
            # Archive old transactions (soft delete)
            tx_result = await db.transactions.update_many(
                {
                    "date": {"$lt": cutoff_date},
                    "archived": {"$ne": True}
                },
                {
                    "$set": {
                        "archived": True,
                        "archived_at": datetime.utcnow()
                    }
                }
            )
            result["archived_transactions"] = tx_result.modified_count
            
            logger.info(f"Archived {result['archived_transactions']} old transactions")
            return result
            
        except Exception as e:
            logger.error(f"Error archiving old data: {e}")
            raise
    
    @staticmethod
    async def export_store_data(store_id: str) -> dict[str, Any]:
        """Export all store data (GDPR data portability).
        
        Args:
            store_id: Store ID
            
        Returns:
            Exported data dictionary
        """
        db = await get_database()
        
        try:
            # Get all transactions
            transactions = []
            async for doc in db.transactions.find({"store_id": store_id}):
                doc["id"] = str(doc["_id"])
                del doc["_id"]
                transactions.append(doc)
            
            # Get all batches
            batches = []
            async for doc in db.upload_batches.find({"store_id": store_id}):
                doc["id"] = str(doc["_id"])
                del doc["_id"]
                batches.append(doc)
            
            return {
                "store_id": store_id,
                "exported_at": datetime.utcnow().isoformat(),
                "transactions": transactions,
                "upload_batches": batches
            }
            
        except Exception as e:
            logger.error(f"Error exporting store data: {e}")
            raise
