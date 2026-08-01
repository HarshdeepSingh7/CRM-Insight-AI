import uuid
from datetime import datetime
from typing import List, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user, RoleChecker
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.ai import CopilotQueryRequest, ChatMessageResponse, ConversationResponse, ApprovalResponse
from app.application.ai.services import LlmGateway, AiSqlAgent
from app.application.ai.commands import ApproveAIActionCommand, ApproveAIActionCommandHandler
from app.domain.ai.entities import AIConversation, AIChatMessage, AIObservabilityLog

router = APIRouter()

# Reusable role guards
require_admin = RoleChecker(allowed_roles=["Administrator"])


@router.post("/chat", response_model=ApiResponse[ChatMessageResponse])
async def ask_copilot_assistant(
    payload: CopilotQueryRequest,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[ChatMessageResponse]:
    """Coordinating AI Chat completions. Logs telemetry cost, tokens, and model version."""
    uow = SqlAlchemyUnitOfWork(db)
    
    # 1. Resolve or create chat conversation session
    async with uow:
        conversation = None
        if payload.conversation_uuid:
            conversation = await uow.ai_conversations.get_by_uuid(tenant_id=tenant_id, conversation_uuid=payload.conversation_uuid)
            
        if not conversation:
            conversation = AIConversation(
                tenant_id=tenant_id,
                user_id=current_user.id,
                title=payload.prompt[:50]
            )
            await uow.ai_conversations.add(conversation)
            await uow.session.flush()

        # 2. Append User query message
        user_message = AIChatMessage(
            tenant_id=tenant_id,
            conversation_id=conversation.id,
            role="user",
            content=payload.prompt
        )
        uow.session.add(user_message)

        # 3. Call LLM Gateway Service
        gateway = LlmGateway()
        start_time = datetime.utcnow()
        response_text = await gateway.get_completion(prompt=payload.prompt)
        latency = int((datetime.utcnow() - start_time).total_seconds() * 1000)

        # 4. Append Assistant response message
        assistant_message = AIChatMessage(
            tenant_id=tenant_id,
            conversation_id=conversation.id,
            role="assistant",
            content=response_text
        )
        uow.session.add(assistant_message)

        # 5. Log Observability Telemetry cost
        log = AIObservabilityLog(
            tenant_id=tenant_id,
            model_name=gateway.default_model,
            tokens_used=len(payload.prompt.split()) + len(response_text.split()), # Mock token estimate
            cost=0.00015,
            latency_ms=latency,
            status="success"
        )
        await uow.ai_observability.add(log)
        
        await uow.commit()

    return ApiResponse(
        success=True,
        data=ChatMessageResponse.model_validate(assistant_message),
        message="Copilot chat response compiled."
    )


@router.post("/sql", response_model=ApiResponse[dict])
async def execute_natural_sql_query(
    payload: CopilotQueryRequest,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[dict]:
    """Compiles natural language to SQL and executes read-only SELECT queries with strict guardrails."""
    uow = SqlAlchemyUnitOfWork(db)
    agent = AiSqlAgent(uow)
    
    # Executes translation, SQL guardrail checks, and database reads
    query_data = await agent.execute_natural_query(natural_language=payload.prompt, tenant_id=tenant_id)
    
    return ApiResponse(
        success=True,
        data=query_data,
        message="AI Natural SQL query completed successfully."
    )


@router.get("/approvals", response_model=ApiResponse[List[ApprovalResponse]])
async def list_pending_ai_actions(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_admin)
) -> ApiResponse[List[ApprovalResponse]]:
    """List pending AI Action Engine execution approvals (Admin access only)."""
    uow = SqlAlchemyUnitOfWork(db)
    approvals = await uow.approvals.list_pending(tenant_id=tenant_id)
    
    return ApiResponse(
        success=True,
        data=[ApprovalResponse.model_validate(app) for app in approvals],
        message="Fetched pending AI actions queue."
    )


@router.post("/approvals/{approval_uuid}/approve", response_model=ApiResponse[ApprovalResponse])
async def approve_and_execute_ai_action(
    approval_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_admin)
) -> ApiResponse[ApprovalResponse]:
    """Approve and trigger a pending AI generated action (Admin access only)."""
    command = ApproveAIActionCommand(
        tenant_id=tenant_id,
        approval_uuid=approval_uuid,
        approver_user_id=current_user.id
    )
    uow = SqlAlchemyUnitOfWork(db)
    handler = ApproveAIActionCommandHandler(uow)
    approval = await handler.handle(command)

    return ApiResponse(
        success=True,
        data=ApprovalResponse.model_validate(approval),
        message="AI action approved and executed successfully."
    )
