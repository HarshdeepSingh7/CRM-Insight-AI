import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# =========================================================================
# COMPANY SCHEMAS
# =========================================================================

class CompanyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    industry: Optional[str] = Field(default=None, max_length=100)
    website: Optional[str] = Field(default=None, max_length=255)
    revenue_bracket: Optional[str] = Field(default=None, max_length=50)


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    industry: Optional[str] = Field(default=None, max_length=100)
    website: Optional[str] = Field(default=None, max_length=255)
    revenue_bracket: Optional[str] = Field(default=None, max_length=50)
    status: Optional[str] = Field(default=None)


class CompanyResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    name: str
    industry: Optional[str]
    website: Optional[str]
    revenue_bracket: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# CONTACT SCHEMAS
# =========================================================================

class ContactCreate(BaseModel):
    customer_id: int
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone_number: Optional[str] = Field(default=None, max_length=30)
    job_title: Optional[str] = Field(default=None, max_length=100)
    relationship_type: str = Field(default="influencer")
    is_primary_contact: bool = Field(default=False)
    emergency_contact_info: Optional[dict] = Field(default=None)
    social_links: Optional[dict] = Field(default=None)
    communication_preferences: Optional[dict] = Field(default=None)


class ContactUpdate(BaseModel):
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = Field(default=None)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    job_title: Optional[str] = Field(default=None, max_length=100)
    relationship_type: Optional[str] = Field(default=None)
    is_primary_contact: Optional[bool] = Field(default=None)
    emergency_contact_info: Optional[dict] = Field(default=None)
    social_links: Optional[dict] = Field(default=None)
    communication_preferences: Optional[dict] = Field(default=None)


class ContactResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: Optional[str]
    job_title: Optional[str]
    relationship_type: str
    is_primary_contact: bool
    emergency_contact_info: Optional[dict]
    social_links: Optional[dict]
    communication_preferences: Optional[dict]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# ADDRESS SCHEMAS
# =========================================================================

class AddressCreate(BaseModel):
    customer_id: int
    city_id: int
    address_type: str = Field(default="billing")
    address_line_1: str = Field(..., min_length=1, max_length=255)
    address_line_2: Optional[str] = Field(default=None, max_length=255)
    postal_code: str = Field(..., min_length=1, max_length=20)
    is_primary: bool = Field(default=False)
    geo_lat: Optional[float] = Field(default=None)
    geo_lng: Optional[float] = Field(default=None)


class AddressResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    city_id: int
    address_type: str
    address_line_1: str
    address_line_2: Optional[str]
    postal_code: str
    is_primary: bool
    geo_lat: Optional[float]
    geo_lng: Optional[float]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# ACTIVITY SCHEMAS
# =========================================================================

class ActivityCreate(BaseModel):
    customer_id: int
    activity_type: str = Field(..., description="Email, Call, Meeting, SMS, WhatsApp")
    subject: str = Field(..., min_length=1, max_length=200)
    notes: Optional[str] = Field(default=None)
    details_json: Optional[dict] = Field(default=None)


class ActivityResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    user_id: int
    activity_type: str
    subject: str
    notes: Optional[str]
    details_json: Optional[dict]
    status: str
    created_at: datetime
    completed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
