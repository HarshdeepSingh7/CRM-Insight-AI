import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, ForeignKey, BigInteger, Column, Table, DateTime, Text, DECIMAL, Boolean, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Company(Base):
    """Domain Entity representing a corporate Client account."""
    __tablename__ = "companies"
    
    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    revenue_bracket: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    active_company_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)

    def validate_invariants(self) -> None:
        if not self.name:
            raise ValueError("Company name cannot be blank.")
        if not self.tenant_id:
            raise ValueError("Company must be bound to a tenant.")


class Contact(Base):
    """Domain Entity representing contact personnel associated with Customers."""
    __tablename__ = "contacts"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    job_title: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    relationship_type: Mapped[str] = mapped_column(String(50), default="influencer") # decision_maker, influencer
    is_primary_contact: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Store emergency configurations, social links, and communication alerts as structured JSON
    emergency_contact_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    social_links: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    communication_preferences: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


class CustomerAddress(Base):
    """Domain Entity representing customer offices, billing, and shipping locations."""
    __tablename__ = "customer_addresses"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    city_id: Mapped[int] = mapped_column(Integer, nullable=False)
    
    address_type: Mapped[str] = mapped_column(String(50), default="billing") # billing, shipping, office
    address_line_1: Mapped[str] = mapped_column(String(255), nullable=False)
    address_line_2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    postal_code: Mapped[str] = mapped_column(String(20), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Geo-coordinates parameters
    geo_lat: Mapped[Optional[float]] = mapped_column(DECIMAL(10, 8), nullable=True)
    geo_lng: Mapped[Optional[float]] = mapped_column(DECIMAL(11, 8), nullable=True)


class Activity(Base):
    """Domain Entity representing the timeline Activity Logs engine."""
    __tablename__ = "activities"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    
    activity_type: Mapped[str] = mapped_column(String(50), nullable=False) # Email, Call, Meeting, SMS, WhatsApp, Webhook
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    details_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # Custom key/values
    
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Attachment(Base):
    """Domain Entity representing files and documents uploaded for customers."""
    __tablename__ = "attachments"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    uploaded_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    version_number: Mapped[int] = mapped_column(default=1)


class CustomerNote(Base):
    """Domain Entity representing rich-text workspace notes."""
    __tablename__ = "customer_notes"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    rich_content: Mapped[str] = mapped_column(Text, nullable=False)
    version_number: Mapped[int] = mapped_column(default=1)
