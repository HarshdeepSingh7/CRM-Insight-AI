import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, ForeignKey, BigInteger, Column, Table, DateTime, DECIMAL, Boolean, JSON, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class AIConversation(Base):
    """Domain Entity representing AI Copilot chat sessions."""
    __tablename__ = "ai_conversations"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="New Conversation")
    
    messages: Mapped[List["AIChatMessage"]] = relationship("AIChatMessage", back_populates="conversation", cascade="all, delete-orphan")


class AIChatMessage(Base):
    """Domain Entity representing messages inside a Copilot session."""
    __tablename__ = "ai_chat_messages"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("ai_conversations.id", ondelete="CASCADE"), nullable=False)
    
    role: Mapped[str] = mapped_column(String(50), nullable=False) # user, assistant, system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # RAG citations & Charts visual data
    citations_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # List of source links
    charts_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # Chart series data

    conversation: Mapped["AIConversation"] = relationship("AIConversation", back_populates="messages")
    approvals: Mapped[List["ActionApproval"]] = relationship("ActionApproval", back_populates="message", cascade="all, delete-orphan")


class PromptTemplate(Base):
    """Domain Entity representing prompt templates registry."""
    __tablename__ = "prompt_templates"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    template_text: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(50), default="v1.0")
    category: Mapped[str] = mapped_column(String(50), default="system") # system, sql, report, email


class ActionApproval(Base):
    """Domain Entity implementing the Action Engine human-in-the-loop approval gate workflow."""
    __tablename__ = "action_approvals"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    message_id: Mapped[int] = mapped_column(ForeignKey("ai_chat_messages.id", ondelete="CASCADE"), nullable=False)
    
    action_type: Mapped[str] = mapped_column(String(100), nullable=False) # create_task, send_email, generate_invoice
    action_parameters_json: Mapped[dict] = mapped_column(JSON, nullable=False) # Parameters dict
    
    status: Mapped[str] = mapped_column(String(50), default="pending") # pending, approved, rejected
    approved_by_user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    message: Mapped["AIChatMessage"] = relationship("AIChatMessage", back_populates="approvals")

    def validate_invariants(self) -> None:
        if self.status == "approved" and not self.approved_by_user_id:
            raise ValueError("An approved action must be bound to an approving user context.")


class AIObservabilityLog(Base):
    """Domain Entity representing prompt logs, token accounting, and cost metrics."""
    __tablename__ = "ai_logs"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(50), default="v1.0")
    
    tokens_used: Mapped[int] = mapped_column(Integer, default=0)
    cost: Mapped[float] = mapped_column(DECIMAL(10, 6), default=0.000000)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    
    status: Mapped[str] = mapped_column(String(50), default="success") # success, error
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
