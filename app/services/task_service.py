"""Task service"""
from typing import Optional

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models import Task, EntityType, TaskStatus, User
from app.schemas import TaskCreate, TaskStatusUpdate
from app.services.activity_log_service import ActivityLogService
from app.services.organization_service import OrganizationService
from app.services.user_service import UserService


class TaskService:
    """Service for managing tasks"""
    
    @staticmethod
    def create_task(
        db: Session,
        task_data: TaskCreate,
        created_by: int
    ) -> Task:
        """
        Create a new task
        
        Args:
            db: Database session
            task_data: Task creation data
            created_by: ID of user creating the task
        
        Returns:
            Created task
        
        Raises:
            HTTPException: If organization not found
        """
        # Verify organization exists
        OrganizationService.get_organization(db, task_data.organization_id)
        
        task = Task(
            title=task_data.title,
            description=task_data.description,
            organization_id=task_data.organization_id,
            status=TaskStatus.OPEN
        )
        
        db.add(task)
        db.commit()
        db.refresh(task)
        
        # Log activity
        ActivityLogService.log_activity(
            db=db,
            entity_type=EntityType.TASK,
            entity_id=task.id,
            action="task_created",
            organization_id=task.organization_id,
            performed_by=created_by,
            details=f"Task '{task.title}' created"
        )
        
        return task
    
    @staticmethod
    def get_task(db: Session, task_id: int) -> Task:
        """
        Get task by ID
        
        Args:
            db: Database session
            task_id: Task ID
        
        Returns:
            Task
        
        Raises:
            HTTPException: If task not found
        """
        task = db.query(Task).filter(Task.id == task_id).first()
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        
        return task
    
    @staticmethod
    def assign_task(
        db: Session,
        task_id: int,
        user_id: int,
        assigned_by: int
    ) -> Task:
        """
        Assign a task to a user
        
        Args:
            db: Database session
            task_id: Task ID
            user_id: User ID to assign to
            assigned_by: ID of user performing the assignment
        
        Returns:
            Updated task
        
        Raises:
            HTTPException: If task or user not found, or users in different orgs
        """
        task = TaskService.get_task(db, task_id)
        user = UserService.get_user(db, user_id)
        
        # Verify user and task are in the same organization
        if user.organization_id != task.organization_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot assign task to user from different organization"
            )
        
        old_assignee = task.assigned_to
        task.assigned_to = user_id
        
        db.commit()
        db.refresh(task)
        
        # Log activity
        details = f"Task '{task.title}' assigned to {user.name}"
        if old_assignee:
            details += f" (previously assigned to user ID {old_assignee})"
        
        ActivityLogService.log_activity(
            db=db,
            entity_type=EntityType.TASK,
            entity_id=task.id,
            action="task_assigned",
            organization_id=task.organization_id,
            performed_by=assigned_by,
            details=details
        )
        
        return task
    
    @staticmethod
    def update_task_status(
        db: Session,
        task_id: int,
        status_update: TaskStatusUpdate,
        updated_by: int
    ) -> Task:
        """
        Update task status
        
        Args:
            db: Database session
            task_id: Task ID
            status_update: New status
            updated_by: ID of user updating the status
        
        Returns:
            Updated task
        """
        task = TaskService.get_task(db, task_id)
        
        old_status = task.status
        task.status = status_update.status
        
        db.commit()
        db.refresh(task)
        
        # Log activity
        ActivityLogService.log_activity(
            db=db,
            entity_type=EntityType.TASK,
            entity_id=task.id,
            action="task_status_updated",
            organization_id=task.organization_id,
            performed_by=updated_by,
            details=f"Task '{task.title}' status changed from {old_status.value} to {task.status.value}"
        )
        
        return task
    
    @staticmethod
    def get_organization_tasks(
        db: Session,
        organization_id: int,
        status_filter: Optional[TaskStatus] = None,
        assigned_to: Optional[int] = None
    ) -> list[Task]:
        """
        Get all tasks for an organization
        
        Args:
            db: Database session
            organization_id: Organization ID
            status_filter: Optional status filter
            assigned_to: Optional filter by assignee
        
        Returns:
            List of tasks
        """
        query = db.query(Task).filter(Task.organization_id == organization_id)
        
        if status_filter:
            query = query.filter(Task.status == status_filter)
        
        if assigned_to:
            query = query.filter(Task.assigned_to == assigned_to)
        
        return query.order_by(Task.created_at.desc()).all()
