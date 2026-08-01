import uuid
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


# =========================================================================
# SUPPORT TICKET & REPLY SCHEMAS
# =========================================================================

class ReplyResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    ticket_id: int
    user_id: Optional[int]
    message: str
    is_public: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketCreate(BaseModel):
    customer_id: int
    subject: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    priority: str = Field(default="medium")


class TicketResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    assigned_agent_id: Optional[int]
    subject: str
    description: str
    priority: str
    status: str
    sla_due_at: Optional[datetime]
    csat_rating: Optional[int]
    created_at: datetime
    replies: List[ReplyResponse] = []

    model_config = ConfigDict(from_attributes=True)


class ReplyCreate(BaseModel):
    message: str = Field(..., min_length=1)
    is_public: bool = Field(default=True)


# =========================================================================
# KNOWLEDGE BASE ARTICLE SCHEMAS
# =========================================================================

class ArticleCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    status: str = Field(default="draft")
    category_id: Optional[int] = Field(default=None)


class ArticleResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    title: str
    content: str
    status: str
    version_number: int
    category_id: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# CUSTOMER SUCCESS SCHEMAS
# =========================================================================

class HealthResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    health_score: int
    engagement_score: int
    subscription_status: str
    renewal_date: Optional[date]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
