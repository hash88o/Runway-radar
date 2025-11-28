"""Transactions API endpoints."""
from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends, Query, Request
from datetime import datetime
from bson import ObjectId
from pymongo import DESCENDING

from app.database.mongodb import get_database
from app.middleware.tenant_isolation import require_store_id, add_store_filter
from app.services.audit_service import AuditService
from app.utils.logger import logger


router = APIRouter(prefix="/api/transactions", tags=["transactions"])


@router.get("")
async def list_transactions(
    store_id: str = Depends(require_store_id),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    category: Optional[str] = None,
    item_name: Optional[str] = None,
):
    """List transactions with pagination and filters.
    
    Args:
        store_id: Store ID from middleware
        page: Page number (1-based)
        page_size: Items per page
        start_date: Filter start date (YYYY-MM-DD)
        end_date: Filter end date (YYYY-MM-DD)
        category: Filter by category
        item_name: Filter by item name
        
    Returns:
        Paginated list of transactions
    """
    db = await get_database()
    collection = db.transactions
    
    # Build query
    query = add_store_filter({}, store_id)
    
    # Date range filter
    if start_date or end_date:
        date_filter = {}
        if start_date:
            try:
                start = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
                date_filter["$gte"] = start
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid start_date format. Use YYYY-MM-DD"
                )
        if end_date:
            try:
                end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
                date_filter["$lte"] = end
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid end_date format. Use YYYY-MM-DD"
                )
        query["date"] = date_filter
    
    # Category filter
    if category:
        query["category"] = category
    
    # Item name filter (case-insensitive)
    if item_name:
        query["item_name_normalized"] = item_name.lower().strip()
    
    # Count total documents
    total = await collection.count_documents(query)
    
    # Calculate pagination
    skip = (page - 1) * page_size
    total_pages = (total + page_size - 1) // page_size
    
    # Fetch documents
    cursor = collection.find(query).sort("date", DESCENDING).skip(skip).limit(page_size)
    transactions = []
    
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        del doc["_id"]
        # Convert Decimal fields to strings for JSON serialization
        for key in ["quantity", "unit_price", "cost_price", "revenue", "cost", "profit", "profit_margin"]:
            if key in doc and doc[key] is not None:
                doc[key] = str(doc[key])
        transactions.append(doc)
    
    return {
        "transactions": transactions,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    }


@router.get("/{transaction_id}")
async def get_transaction(
    transaction_id: str,
    store_id: str = Depends(require_store_id)
):
    """Get single transaction by ID.
    
    Args:
        transaction_id: Transaction ID
        store_id: Store ID from middleware
        
    Returns:
        Transaction document
    """
    db = await get_database()
    collection = db.transactions
    
    transaction = await collection.find_one({
        "_id": ObjectId(transaction_id),
        "store_id": store_id
    })
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    transaction["id"] = str(transaction["_id"])
    del transaction["_id"]
    
    # Convert Decimal fields
    for key in ["quantity", "unit_price", "cost_price", "revenue", "cost", "profit", "profit_margin"]:
        if key in transaction and transaction[key] is not None:
            transaction[key] = str(transaction[key])
    
    return transaction


@router.delete("/{transaction_id}")
async def delete_transaction(
    request: Request,
    transaction_id: str,
    store_id: str = Depends(require_store_id)
):
    """Soft delete a transaction.
    
    Args:
        request: FastAPI request object
        transaction_id: Transaction ID
        store_id: Store ID from middleware
        
    Returns:
        Deletion result
    """
    db = await get_database()
    collection = db.transactions
    
    result = await collection.update_one(
        {
            "_id": ObjectId(transaction_id),
            "store_id": store_id
        },
        {
            "$set": {
                "deleted_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    # Audit log
    await AuditService.log_action(
        store_id=store_id,
        action="delete",
        resource_type="transaction",
        resource_id=transaction_id,
        request=request
    )
    
    return {"message": "Transaction deleted", "id": transaction_id}
