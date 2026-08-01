import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Tenant(Base):
    """Domain Entity representing a tenant in the multi-tenant CRM."""
    __tablename__ = "domain_tenants"
    
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)


class Organization(Base):
    """Domain Entity representing an organization unit within a Tenant."""
    __tablename__ = "domain_organizations"
    
    tenant_id: Mapped[int] = mapped_column(nullable=False) # Maps logically to Tenant id
    name: Mapped[str] = mapped_column(String(150), nullable=False)
