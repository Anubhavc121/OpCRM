"""Access control and authorization logic"""
from typing import Optional

from fastapi import Header, HTTPException, status
from sqlalchemy.orm import Session

from app.models import User, UserRole, Task


class AccessControl:
    """Role-based access control"""
    
    @staticmethod
    def get_current_user(db: Session, user_id: Optional[int]) -> User:
        """Get current user from mock header"""
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User ID header required (X-User-ID)"
            )
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return user
    
    @staticmethod
    def check_admin(user: User) -> None:
        """Check if user is admin"""
        if user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
    
    @staticmethod
    def check_manager_or_admin(user: User) -> None:
        """Check if user is manager or admin"""
        if user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Manager or admin access required"
            )
    
    @staticmethod
    def check_task_access(user: User, task: Task, allow_view: bool = False) -> None:
        """
        Check if user has access to a task
        
        Args:
            user: Current user
            task: Task to check access for
            allow_view: If True, operators can view any task in their org
        """
        # Admin and managers have full access
        if user.role in [UserRole.ADMIN, UserRole.MANAGER]:
            return
        
        # Operators can only access their assigned tasks (or view if allowed)
        if user.role == UserRole.OPERATOR:
            if allow_view:
                # Allow viewing any task in the same organization
                if user.organization_id != task.organization_id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Access denied to task from different organization"
                    )
            else:
                # Only allow access to assigned tasks
                if task.assigned_to != user.id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Access denied: task not assigned to you"
                    )
    
    @staticmethod
    def check_organization_access(user: User, organization_id: int) -> None:
        """Check if user has access to organization"""
        if user.organization_id != organization_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to different organization"
            )


# Dependency for getting current user from header
async def get_current_user_dep(
    x_user_id: Optional[int] = Header(None),
    db: Session = None
) -> User:
    """Dependency for getting current user"""
    return AccessControl.get_current_user(db, x_user_id)
