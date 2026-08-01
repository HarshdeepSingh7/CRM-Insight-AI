import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import (
    IAIConversationRepository,
    IPromptTemplateRepository,
    IActionApprovalRepository,
    IAIObservabilityRepository
)
from app.domain.ai.entities import AIConversation, AIChatMessage, PromptTemplate, ActionApproval, AIObservabilityLog


class SqlAlchemyAIConversationRepository(IAIConversationRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, conversation_uuid: uuid.UUID) -> Optional[AIConversation]:
        """Fetch AIConversation, eager loading chat message threads."""
        stmt = (
            select(AIConversation)
            .options(selectinload(AIConversation.messages))
            .where(
                and_(
                    AIConversation.tenant_id == tenant_id,
                    AIConversation.uuid == conversation_uuid,
                    AIConversation.deleted_at == None
                )
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(self, tenant_id: int, user_id: int) -> List[AIConversation]:
        stmt = (
            select(AIConversation)
            .where(
                and_(
                    AIConversation.tenant_id == tenant_id,
                    AIConversation.user_id == user_id,
                    AIConversation.deleted_at == None
                )
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, conversation: AIConversation) -> AIConversation:
        self.session.add(conversation)
        return conversation


class SqlAlchemyPromptTemplateRepository(IPromptTemplateRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_name(self, tenant_id: int, name: str) -> Optional[PromptTemplate]:
        stmt = select(PromptTemplate).where(
            and_(
                PromptTemplate.tenant_id == tenant_id,
                PromptTemplate.name == name,
                PromptTemplate.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, template: PromptTemplate) -> PromptTemplate:
        self.session.add(template)
        return template


class SqlAlchemyActionApprovalRepository(IActionApprovalRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, approval_uuid: uuid.UUID) -> Optional[ActionApproval]:
        stmt = select(ActionApproval).where(
            and_(
                ActionApproval.tenant_id == tenant_id,
                ActionApproval.uuid == approval_uuid,
                ActionApproval.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_pending(self, tenant_id: int) -> List[ActionApproval]:
        stmt = select(ActionApproval).where(
            and_(
                ActionApproval.tenant_id == tenant_id,
                ActionApproval.status == "pending",
                ActionApproval.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, approval: ActionApproval) -> ActionApproval:
        self.session.add(approval)
        return approval


class SqlAlchemyAIObservabilityRepository(IAIObservabilityRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, log: AIObservabilityLog) -> AIObservabilityLog:
        self.session.add(log)
        return log
