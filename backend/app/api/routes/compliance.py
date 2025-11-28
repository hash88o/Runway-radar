"""Compliance and GDPR API endpoints."""
from fastapi import APIRouter, HTTPException, status, Depends
from app.services.compliance_service import ComplianceService
from app.middleware.tenant_isolation import require_store_id


router = APIRouter(prefix="/api/compliance", tags=["compliance"])


@router.post("/export")
async def export_store_data(store_id: str = Depends(require_store_id)):
    """Export all store data (GDPR data portability).
    
    Args:
        store_id: Store ID from middleware
        
    Returns:
        Exported data
    """
    try:
        return await ComplianceService.export_store_data(store_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export data: {str(e)}"
        )


@router.delete("/delete-all")
async def delete_all_store_data(store_id: str = Depends(require_store_id)):
    """Delete all store data (GDPR right to deletion).
    
    WARNING: This action is irreversible!
    
    Args:
        store_id: Store ID from middleware
        
    Returns:
        Deletion summary
    """
    try:
        return await ComplianceService.delete_store_data(store_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete data: {str(e)}"
        )
