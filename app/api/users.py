"""User API endpoints"""
from typing import Optional

from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import AccessControl
from app.models import User
from app.schemas import UserCreate, UserResponse
from app.services import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user"
)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    x_user_id: Optional[int] = Header(None)
):
    """
    Create a new user under an organization.
    
    Requires X-User-ID header for activity logging.
    
    - **name**: User's full name
    - **email**: Unique email address
    - **role**: User role (admin, manager, operator)
    - **organization_id**: Organization the user belongs to
    """
    # Get current user for logging (optional)
    current_user = None
    if x_user_id:
        try:
            current_user = AccessControl.get_current_user(db, x_user_id)
        except:
            pass  # Allow user creation without auth for initial setup
    
    created_by = current_user.id if current_user else None
    return UserService.create_user(db, user, created_by=created_by)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID"
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user details by ID."""
    return UserService.get_user(db, user_id)
