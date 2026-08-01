import uuid
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field, ConfigDict


# =========================================================================
# CHAT MESSAGE & CONVERSATION SCHEMAS
# =========================================================================

class ApprovalResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    message_id: int
    action_type: str
    action_parameters_json: dict
    status: str
    approved_by_user_id: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatMessageResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    role: str
    content: str
    citations_json: Optional[dict]
    charts_json: Optional[dict]
    created_at: datetime
    approvals: List[ApprovalResponse] = []

    model_config = ConfigDict(from_attributes=True)


class ConversationResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    user_id: int
    title: str
    created_at: datetime
    messages: List[ChatMessageResponse] = []

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# AI QUERY INPUT SCHEMAS
# =========================================================================

class CopilotQueryRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="Natural language question or command.")
    conversation_uuid: Optional[uuid.UUID] = Field(default=None, description="Optional chat session history key.")
