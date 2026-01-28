"""User service"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models import User, EntityType
from app.schemas import UserCreate
from app.services.activity_log_service import ActivityLogService
from app.services.organization_service import OrganizationService


class UserService:
    """Service for managing users"""
    
    @staticmethod
    def create_user(
        db: Session,
        user_data: UserCreate,
        created_by: int = None
    ) -> User:
        """
        Create a new user
        
        Args:
            db: Database session
            user_data: User creation data
            created_by: ID of user creating this user
        
        Returns:
            Created user
        
        Raises:
            HTTPException: If email already exists or organization not found
        """
        # Verify organization exists
        OrganizationService.get_organization(db, user_data.organization_id)
        
        user = User(
            name=user_data.name,
            email=user_data.email,
            role=user_data.role,
            organization_id=user_data.organization_id
        )
        
        try:
            db.add(user)
            db.commit()
            db.refresh(user)
            
            # Log activity
            ActivityLogService.log_activity(
                db=db,
                entity_type=EntityType.USER,
                entity_id=user.id,
                action="user_created",
                organization_id=user.organization_id,
                performed_by=created_by,
                details=f"User '{user.name}' ({user.email}) created with role {user.role.value}"
            )
            
            return user
            
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
    
    @staticmethod
    def get_user(db: Session, user_id: int) -> User:
        """
        Get user by ID
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            User
        
        Raises:
            HTTPException: If user not found
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return user
