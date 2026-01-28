"""Organization service"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models import Organization, EntityType
from app.schemas import OrganizationCreate
from app.services.activity_log_service import ActivityLogService


class OrganizationService:
    """Service for managing organizations"""
    
    @staticmethod
    def create_organization(
        db: Session,
        organization_data: OrganizationCreate
    ) -> Organization:
        """
        Create a new organization
        
        Args:
            db: Database session
            organization_data: Organization creation data
        
        Returns:
            Created organization
        
        Raises:
            HTTPException: If organization name already exists
        """
        organization = Organization(name=organization_data.name)
        
        try:
            db.add(organization)
            db.commit()
            db.refresh(organization)
            
            # Log activity
            ActivityLogService.log_activity(
                db=db,
                entity_type=EntityType.ORGANIZATION,
                entity_id=organization.id,
                action="organization_created",
                organization_id=organization.id,
                details=f"Organization '{organization.name}' created"
            )
            
            return organization
            
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization with this name already exists"
            )
    
    @staticmethod
    def get_organization(db: Session, organization_id: int) -> Organization:
        """
        Get organization by ID
        
        Args:
            db: Database session
            organization_id: Organization ID
        
        Returns:
            Organization
        
        Raises:
            HTTPException: If organization not found
        """
        organization = db.query(Organization).filter(
            Organization.id == organization_id
        ).first()
        
        if not organization:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Organization not found"
            )
        
        return organization
