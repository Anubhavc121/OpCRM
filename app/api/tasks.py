"""Task API endpoints"""
from typing import Optional, List

from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import AccessControl
from app.models import User, TaskStatus
from app.schemas import TaskCreate, TaskAssign, TaskStatusUpdate, TaskResponse
from app.services import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task"
)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Create a new task.
    
    Requires X-User-ID header.
    Access: Manager and Admin roles only.
    
    - **title**: Task title
    - **description**: Optional task description
    - **organization_id**: Organization the task belongs to
    """
    current_user = AccessControl.get_current_user(db, x_user_id)
    
    # Check permissions: only managers and admins can create tasks
    AccessControl.check_manager_or_admin(current_user)
    
    # Check organization access
    AccessControl.check_organization_access(current_user, task.organization_id)
    
    return TaskService.create_task(db, task, created_by=current_user.id)


@router.post(
    "/{task_id}/assign",
    response_model=TaskResponse,
    summary="Assign a task to a user"
)
def assign_task(
    task_id: int,
    assignment: TaskAssign,
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Assign a task to a user.
    
    Requires X-User-ID header.
    Access: Manager and Admin roles only.
    
    - **user_id**: ID of user to assign the task to
    """
    current_user = AccessControl.get_current_user(db, x_user_id)
    
    # Check permissions: only managers and admins can assign tasks
    AccessControl.check_manager_or_admin(current_user)
    
    # Get task and check organization access
    task = TaskService.get_task(db, task_id)
    AccessControl.check_organization_access(current_user, task.organization_id)
    
    return TaskService.assign_task(
        db,
        task_id,
        assignment.user_id,
        assigned_by=current_user.id
    )


@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse,
    summary="Update task status"
)
def update_task_status(
    task_id: int,
    status_update: TaskStatusUpdate,
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Update task status.
    
    Requires X-User-ID header.
    Access:
    - Admin and Manager: can update any task
    - Operator: can only update tasks assigned to them
    
    - **status**: New task status (open, in_progress, completed)
    """
    current_user = AccessControl.get_current_user(db, x_user_id)
    
    # Get task
    task = TaskService.get_task(db, task_id)
    
    # Check access: operators can only update their own tasks
    AccessControl.check_task_access(current_user, task, allow_view=False)
    
    return TaskService.update_task_status(
        db,
        task_id,
        status_update,
        updated_by=current_user.id
    )


@router.get(
    "",
    response_model=List[TaskResponse],
    summary="Get all tasks for an organization"
)
def get_tasks(
    organization_id: int,
    status: Optional[TaskStatus] = None,
    assigned_to: Optional[int] = None,
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Get all tasks for an organization.
    
    Requires X-User-ID header.
    Access:
    - Admin and Manager: can view all tasks
    - Operator: can only view tasks in their organization
    
    Query parameters:
    - **organization_id**: Organization ID (required)
    - **status**: Filter by status (optional)
    - **assigned_to**: Filter by assignee user ID (optional)
    """
    current_user = AccessControl.get_current_user(db, x_user_id)
    
    # Check organization access
    AccessControl.check_organization_access(current_user, organization_id)
    
    return TaskService.get_organization_tasks(
        db,
        organization_id,
        status_filter=status,
        assigned_to=assigned_to
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get task by ID"
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Get task details by ID.
    
    Requires X-User-ID header.
    Access:
    - Admin and Manager: can view any task
    - Operator: can view any task in their organization
    """
    current_user = AccessControl.get_current_user(db, x_user_id)
    
    task = TaskService.get_task(db, task_id)
    
    # Check access: allow operators to view tasks in their org
    AccessControl.check_task_access(current_user, task, allow_view=True)
    
    return task
