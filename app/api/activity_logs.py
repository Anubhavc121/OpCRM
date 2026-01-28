"""Activity log API endpoints"""
from typing import Optional, List

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import AccessControl
from app.schemas import ActivityLogResponse
from app.services import ActivityLogService

router = APIRouter(prefix="/activity-logs", tags=["activity-logs"])


@router.get(
    "",
    response_model=List[ActivityLogResponse],
    summary="Get activity logs for an organization"
)
def get_activity_logs(
    organization_id: int,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Get activity logs for an organization.
    
    Requires X-User-ID header.
    All authenticated users can view logs for their organization.
    
    Query parameters:
    - **organization_id**: Organization ID (required)
    - **limit**: Maximum number of logs to return (default: 100, max: 500)
    - **offset**: Number of logs to skip (default: 0)
    """
    current_user = AccessControl.get_current_user(db, x_user_id)
    
    # Check organization access
    AccessControl.check_organization_access(current_user, organization_id)
    
    return ActivityLogService.get_organization_logs(
        db,
        organization_id,
        limit=limit,
        offset=offset
    )
