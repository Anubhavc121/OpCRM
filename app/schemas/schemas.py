"""Pydantic schemas for request/response validation"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models import UserRole, TaskStatus, EntityType


# Organization Schemas
class OrganizationCreate(BaseModel):
    """Schema for creating an organization"""
    name: str = Field(..., min_length=1, max_length=255)


class OrganizationResponse(BaseModel):
    """Schema for organization response"""
    id: int
    name: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# User Schemas
class UserCreate(BaseModel):
    """Schema for creating a user"""
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    role: UserRole
    organization_id: int


class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    name: str
    email: str
    role: UserRole
    organization_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Task Schemas
class TaskCreate(BaseModel):
    """Schema for creating a task"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    organization_id: int


class TaskAssign(BaseModel):
    """Schema for assigning a task"""
    user_id: int


class TaskStatusUpdate(BaseModel):
    """Schema for updating task status"""
    status: TaskStatus


class TaskResponse(BaseModel):
    """Schema for task response"""
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    assigned_to: Optional[int]
    organization_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Activity Log Schemas
class ActivityLogResponse(BaseModel):
    """Schema for activity log response"""
    id: int
    entity_type: EntityType
    entity_id: int
    action: str
    organization_id: int
    performed_by: Optional[int]
    timestamp: datetime
    details: Optional[str]
    
    class Config:
        from_attributes = True


# Error Schema
class ErrorResponse(BaseModel):
    """Schema for error responses"""
    detail: str
