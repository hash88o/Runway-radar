"""MongoDB index definitions."""
from app.database.mongodb import get_database


async def create_indexes() -> None:
    """Create all necessary indexes for optimal query performance."""
    db = await get_database()
    
    # Transactions collection indexes
    transactions_collection = db.transactions
    
    # Compound index for common queries: store_id + date
    await transactions_collection.create_index([
        ("store_id", 1),
        ("date", -1)
    ])
    
    # Index for item lookups
    await transactions_collection.create_index([
        ("store_id", 1),
        ("item_name_normalized", 1)
    ])
    
    # Index for category queries
    await transactions_collection.create_index([
        ("store_id", 1),
        ("category", 1),
        ("date", -1)
    ])
    
    # Index for batch tracking
    await transactions_collection.create_index("upload_batch_id")
    
    # Unique index on store_id for stores collection
    stores_collection = db.stores
    await stores_collection.create_index("store_id", unique=True)
    
    # Index for upload batches
    batches_collection = db.upload_batches
    await batches_collection.create_index([
        ("store_id", 1),
        ("created_at", -1)
    ])
    
    # Index for audit logs
    audit_collection = db.audit_logs
    await audit_collection.create_index([
        ("store_id", 1),
        ("timestamp", -1)
    ])
