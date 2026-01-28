"""Activity logging service"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models import ActivityLog, EntityType


class ActivityLogService:
    """Service for managing activity logs"""
    
    @staticmethod
    def log_activity(
        db: Session,
        entity_type: EntityType,
        entity_id: int,
        action: str,
        organization_id: int,
        performed_by: Optional[int] = None,
        details: Optional[str] = None
    ) -> ActivityLog:
        """
        Create an activity log entry
        
        Args:
            db: Database session
            entity_type: Type of entity (task, user, organization)
            entity_id: ID of the entity
            action: Action performed
            organization_id: Organization ID
            performed_by: User ID who performed the action
            details: Additional details
        
        Returns:
            Created activity log
        """
        activity_log = ActivityLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            organization_id=organization_id,
            performed_by=performed_by,
            details=details
        )
        
        db.add(activity_log)
        db.commit()
        db.refresh(activity_log)
        
        return activity_log
    
    @staticmethod
    def get_organization_logs(
        db: Session,
        organization_id: int,
        limit: int = 100,
        offset: int = 0
    ) -> list[ActivityLog]:
        """
        Get activity logs for an organization
        
        Args:
            db: Database session
            organization_id: Organization ID
            limit: Maximum number of logs to return
            offset: Number of logs to skip
        
        Returns:
            List of activity logs
        """
        return (
            db.query(ActivityLog)
            .filter(ActivityLog.organization_id == organization_id)
            .order_by(ActivityLog.timestamp.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )
