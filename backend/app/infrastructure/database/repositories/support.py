import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import (
    ITicketRepository,
    ITicketReplyRepository,
    IKBArticleRepository,
    IEmailLogRepository,
    ICustomerHealthRepository
)
from app.domain.support.entities import SupportTicket, TicketReply, KBArticle, EmailLog, CustomerSuccessHealth


class SqlAlchemyTicketRepository(ITicketRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, ticket_uuid: uuid.UUID) -> Optional[SupportTicket]:
        """Fetch SupportTicket, eager loading replies."""
        stmt = (
            select(SupportTicket)
            .options(selectinload(SupportTicket.replies))
            .where(
                and_(
                    SupportTicket.tenant_id == tenant_id,
                    SupportTicket.uuid == ticket_uuid,
                    SupportTicket.deleted_at == None
                )
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(self, tenant_id: int, skip: int = 0, limit: int = 100) -> List[SupportTicket]:
        """List active help desk tickets for a tenant."""
        stmt = (
            select(SupportTicket)
            .where(
                and_(
                    SupportTicket.tenant_id == tenant_id,
                    SupportTicket.deleted_at == None
                )
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, ticket: SupportTicket) -> SupportTicket:
        self.session.add(ticket)
        return ticket


class SqlAlchemyTicketReplyRepository(ITicketReplyRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_by_ticket_id(self, tenant_id: int, ticket_id: int) -> List[TicketReply]:
        stmt = select(TicketReply).where(
            and_(
                TicketReply.tenant_id == tenant_id,
                TicketReply.ticket_id == ticket_id,
                TicketReply.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, reply: TicketReply) -> TicketReply:
        self.session.add(reply)
        return reply


class SqlAlchemyKBArticleRepository(IKBArticleRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, article_uuid: uuid.UUID) -> Optional[KBArticle]:
        stmt = select(KBArticle).where(
            and_(
                KBArticle.tenant_id == tenant_id,
                KBArticle.uuid == article_uuid,
                KBArticle.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search(self, tenant_id: int, query: str, skip: int = 0, limit: int = 100) -> List[KBArticle]:
        pattern = f"%{query}%"
        stmt = (
            select(KBArticle)
            .where(
                and_(
                    KBArticle.tenant_id == tenant_id,
                    KBArticle.deleted_at == None,
                    or_(
                        KBArticle.title.ilike(pattern),
                        KBArticle.content.ilike(pattern)
                    )
                )
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, article: KBArticle) -> KBArticle:
        self.session.add(article)
        return article


class SqlAlchemyEmailLogRepository(IEmailLogRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_queued(self, tenant_id: int) -> List[EmailLog]:
        stmt = select(EmailLog).where(
            and_(
                EmailLog.tenant_id == tenant_id,
                EmailLog.status == "queued",
                EmailLog.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, log: EmailLog) -> EmailLog:
        self.session.add(log)
        return log


class SqlAlchemyCustomerHealthRepository(ICustomerHealthRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_customer_id(self, tenant_id: int, customer_id: int) -> Optional[CustomerSuccessHealth]:
        stmt = select(CustomerSuccessHealth).where(
            and_(
                CustomerSuccessHealth.tenant_id == tenant_id,
                CustomerSuccessHealth.customer_id == customer_id,
                CustomerSuccessHealth.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, health: CustomerSuccessHealth) -> CustomerSuccessHealth:
        self.session.add(health)
        return health
