import uuid
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy import String, ForeignKey, BigInteger, Column, Table, DateTime, Date, Boolean, JSON, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class SupportTicket(Base):
    """Domain Entity representing support cases and issues."""
    __tablename__ = "support_tickets"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    assigned_agent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(50), default="medium") # low, medium, high, critical
    status: Mapped[str] = mapped_column(String(50), default="open") # open, in_progress, resolved, closed
    
    # SLA & CSAT Ratings
    sla_due_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    csat_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True) # Range 1 to 5

    replies: Mapped[List["TicketReply"]] = relationship("TicketReply", back_populates="ticket", cascade="all, delete-orphan")

    def validate_invariants(self) -> None:
        if self.csat_rating is not None and not (1 <= self.csat_rating <= 5):
            raise ValueError("CSAT Rating must range from 1 to 5.")


class TicketReply(Base):
    """Domain Entity representing updates on support cases."""
    __tablename__ = "ticket_replies"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("support_tickets.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True) # None means customer reply

    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True) # False for internal agent notes

    ticket: Mapped["SupportTicket"] = relationship("SupportTicket", back_populates="replies")


class KBArticle(Base):
    """Domain Entity representing Knowledge Base documentation articles."""
    __tablename__ = "kb_articles"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="draft") # draft, published, archived
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    category_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)


class EmailLog(Base):
    """Domain Entity representing email platform transmission history."""
    __tablename__ = "emails"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    sender: Mapped[str] = mapped_column(String(150), nullable=False)
    recipient: Mapped[str] = mapped_column(String(150), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    body_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    body_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Tracking parameters
    status: Mapped[str] = mapped_column(String(50), default="queued") # queued, sent, failed, bounced
    open_rate: Mapped[int] = mapped_column(Integer, default=0) # 0 or 100 for single email
    click_rate: Mapped[int] = mapped_column(Integer, default=0)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class CustomerSuccessHealth(Base):
    """Domain Entity representing Customer Success metrics."""
    __tablename__ = "customer_health"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    health_score: Mapped[int] = mapped_column(Integer, default=100) # Range 0 to 100
    engagement_score: Mapped[int] = mapped_column(Integer, default=100)
    subscription_status: Mapped[str] = mapped_column(String(50), default="trial") # trial, active, past_due, canceled
    renewal_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    def validate_invariants(self) -> None:
        if not (0 <= self.health_score <= 100):
            raise ValueError("Health score must range from 0 to 100.")
        if not (0 <= self.engagement_score <= 100):
            raise ValueError("Engagement score must range from 0 to 100.")
