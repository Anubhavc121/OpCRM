"""Organization API endpoints"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import OrganizationCreate, OrganizationResponse
from app.services import OrganizationService

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new organization"
)
def create_organization(
    organization: OrganizationCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new organization.
    
    - **name**: Unique organization name
    """
    return OrganizationService.create_organization(db, organization)


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Get organization by ID"
)
def get_organization(
    organization_id: int,
    db: Session = Depends(get_db)
):
    """Get organization details by ID."""
    return OrganizationService.get_organization(db, organization_id)
