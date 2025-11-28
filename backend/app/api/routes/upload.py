"""File upload API endpoint."""
import os
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.utils.security import sanitize_filename, validate_file_extension, prevent_path_traversal
from app.middleware.tenant_isolation import require_store_id
from app.middleware.rate_limit import rate_limit_middleware
from app.services.file_parser import FileParser
from app.services.data_processor import DataProcessor
from app.services.deduplication import generate_transaction_hash
from app.services.audit_service import AuditService
from app.database.mongodb import get_database
from app.utils.logger import logger
from datetime import datetime
from bson import ObjectId


router = APIRouter(prefix="/api/upload", tags=["upload"])


@router.post("")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    store_id: str = Depends(require_store_id)
):
    """Upload and process CSV, PDF, or Excel file.
    
    Args:
        request: FastAPI request object
        file: Uploaded file
        store_id: Store ID from middleware
        
    Returns:
        Upload result with batch information
    """
    # Rate limiting for uploads
    await rate_limit_middleware(
        request,
        max_requests=settings.rate_limit_upload_per_minute,
        window_seconds=60
    )
    
    # Validate file extension
    if not validate_file_extension(file.filename or "", settings.allowed_file_extensions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(settings.allowed_file_extensions)}"
        )
    
    # Validate file size
    file_content = await file.read()
    file_size = len(file_content)
    
    if file_size > settings.max_upload_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.max_upload_size / 1024 / 1024}MB"
        )
    
    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is empty"
        )
    
    # Sanitize filename
    safe_filename = sanitize_filename(file.filename or "upload")
    file_ext = Path(safe_filename).suffix.lower()
    
    # Create upload directory if it doesn't exist
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Save file to disk
    try:
        file_path = prevent_path_traversal(safe_filename, str(upload_dir))
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Create upload batch record
    db = await get_database()
    batch_collection = db.upload_batches
    
    batch_data = {
        "store_id": store_id,
        "filename": safe_filename,
        "file_type": file_ext,
        "status": "processing",
        "rows_processed": 0,
        "rows_successful": 0,
        "rows_failed": 0,
        "duplicates_found": 0,
        "errors": [],
        "created_at": datetime.utcnow()
    }
    
    batch_result = await batch_collection.insert_one(batch_data)
    batch_id = str(batch_result.inserted_id)
    
    # Process file asynchronously (in production, use Celery)
    try:
        # Parse file
        file_parser = FileParser()
        rows = file_parser.parse_file(file_path, file_ext)
        
        if not rows:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No data found in file"
            )
        
        # Process transactions
        data_processor = DataProcessor()
        transactions_collection = db.transactions
        
        successful = 0
        failed = 0
        duplicates = 0
        errors = []
        
        # Get existing transaction hashes for duplicate detection
        existing_hashes = set()
        async for doc in transactions_collection.find(
            {"store_id": store_id},
            {"transaction_hash": 1}
        ):
            if doc.get("transaction_hash"):
                existing_hashes.add(doc["transaction_hash"])
        
        # Process each row
        transactions_to_insert = []
        
        for idx, row in enumerate(rows, 1):
            try:
                transaction = data_processor.validate_and_process_transaction(
                    row,
                    store_id=store_id,
                    upload_batch_id=batch_id
                )
                
                if transaction is None:
                    failed += 1
                    errors.extend([
                        {
                            "row": idx,
                            "error": err["error"],
                            "field": err.get("field", "unknown")
                        }
                        for err in data_processor.get_errors()
                    ])
                    continue
                
                # Check for duplicates
                tx_hash = transaction.get("transaction_hash")
                if tx_hash in existing_hashes:
                    duplicates += 1
                    transaction["is_duplicate"] = True
                else:
                    existing_hashes.add(tx_hash)
                
                transactions_to_insert.append(transaction)
                successful += 1
                
            except Exception as e:
                failed += 1
                errors.append({
                    "row": idx,
                    "error": str(e),
                    "field": "general"
                })
                logger.error(f"Error processing row {idx}: {e}")
        
        # Bulk insert transactions
        if transactions_to_insert:
            await transactions_collection.insert_many(transactions_to_insert)
        
        # Update batch status
        await batch_collection.update_one(
            {"_id": ObjectId(batch_id)},
            {
                "$set": {
                    "status": "completed",
                    "rows_processed": len(rows),
                    "rows_successful": successful,
                    "rows_failed": failed,
                    "duplicates_found": duplicates,
                    "errors": errors[:100],  # Limit errors to first 100
                    "completed_at": datetime.utcnow()
                }
            }
        )
        
        # Audit log
        await AuditService.log_action(
            store_id=store_id,
            action="upload",
            resource_type="batch",
            resource_id=batch_id,
            changes={"rows_successful": successful, "rows_failed": failed},
            request=request
        )
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "batch_id": batch_id,
                "status": "completed",
                "rows_processed": len(rows),
                "rows_successful": successful,
                "rows_failed": failed,
                "duplicates_found": duplicates,
                "errors": errors[:10]  # Return first 10 errors
            }
        )
        
    except Exception as e:
        # Update batch status to failed
        await batch_collection.update_one(
            {"_id": ObjectId(batch_id)},
            {
                "$set": {
                    "status": "failed",
                    "errors": [{"error": str(e)}],
                    "completed_at": datetime.utcnow()
                }
            }
        )
        
        logger.error(f"File processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File processing failed: {str(e)}"
        )
    
    finally:
        # Clean up uploaded file (optional - might want to keep for audit)
        try:
            if file_path.exists():
                # Keep files for now, can add cleanup job later
                pass
        except Exception as e:
            logger.warning(f"Error cleaning up file: {e}")


@router.get("/{batch_id}/status")
async def get_upload_status(
    batch_id: str,
    store_id: str = Depends(require_store_id)
):
    """Get upload batch status.
    
    Args:
        batch_id: Upload batch ID
        store_id: Store ID from middleware
        
    Returns:
        Batch status information
    """
    db = await get_database()
    batch_collection = db.upload_batches
    
    batch = await batch_collection.find_one({
        "_id": ObjectId(batch_id),
        "store_id": store_id
    })
    
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload batch not found"
        )
    
    batch["id"] = str(batch["_id"])
    del batch["_id"]
    
    return batch
