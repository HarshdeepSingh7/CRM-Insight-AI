from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.infrastructure.database.repositories.customer import SqlAlchemyCustomerRepository
from app.infrastructure.database.repositories.user import SqlAlchemyUserRepository, SqlAlchemyRoleRepository
from app.infrastructure.database.repositories.crm import (
    SqlAlchemyCompanyRepository,
    SqlAlchemyContactRepository,
    SqlAlchemyAddressRepository,
    SqlAlchemyActivityRepository,
    SqlAlchemyAttachmentRepository,
    SqlAlchemyNoteRepository
)
from app.infrastructure.database.repositories.sales import (
    SqlAlchemyPipelineRepository,
    SqlAlchemyDealRepository,
    SqlAlchemyLeadRepository,
    SqlAlchemyProductRepository,
    SqlAlchemyOrderRepository,
    SqlAlchemyInvoiceRepository,
    SqlAlchemyPaymentRepository
)
from app.infrastructure.database.repositories.support import (
    SqlAlchemyTicketRepository,
    SqlAlchemyTicketReplyRepository,
    SqlAlchemyKBArticleRepository,
    SqlAlchemyEmailLogRepository,
    SqlAlchemyCustomerHealthRepository
)
from app.infrastructure.database.repositories.analytics import (
    SqlAlchemyReportTemplateRepository,
    SqlAlchemySavedReportRepository,
    SqlAlchemyForecastRepository,
    SqlAlchemyKPIMetricRepository,
    SqlAlchemyMLModelRepository
)
from app.infrastructure.database.repositories.ai import (
    SqlAlchemyAIConversationRepository,
    SqlAlchemyPromptTemplateRepository,
    SqlAlchemyActionApprovalRepository,
    SqlAlchemyAIObservabilityRepository
)


class SqlAlchemyUnitOfWork(IUnitOfWork):
    """SQLAlchemy implementation of the Unit of Work interface."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.customers = SqlAlchemyCustomerRepository(self.session)
        self.users = SqlAlchemyUserRepository(self.session)
        self.roles = SqlAlchemyRoleRepository(self.session)
        
        # Instantiate CRM Core repositories
        self.companies = SqlAlchemyCompanyRepository(self.session)
        self.contacts = SqlAlchemyContactRepository(self.session)
        self.addresses = SqlAlchemyAddressRepository(self.session)
        self.activities = SqlAlchemyActivityRepository(self.session)
        self.attachments = SqlAlchemyAttachmentRepository(self.session)
        self.notes = SqlAlchemyNoteRepository(self.session)

        # Instantiate Sales Engine repositories
        self.pipelines = SqlAlchemyPipelineRepository(self.session)
        self.deals = SqlAlchemyDealRepository(self.session)
        self.leads = SqlAlchemyLeadRepository(self.session)
        self.products = SqlAlchemyProductRepository(self.session)
        self.orders = SqlAlchemyOrderRepository(self.session)
        self.invoices = SqlAlchemyInvoiceRepository(self.session)
        self.payments = SqlAlchemyPaymentRepository(self.session)

        # Instantiate Support & Success repositories
        self.tickets = SqlAlchemyTicketRepository(self.session)
        self.ticket_replies = SqlAlchemyTicketReplyRepository(self.session)
        self.kb_articles = SqlAlchemyKBArticleRepository(self.session)
        self.emails = SqlAlchemyEmailLogRepository(self.session)
        self.customer_health = SqlAlchemyCustomerHealthRepository(self.session)

        # Instantiate Business Intelligence & Forecasting repositories
        self.report_templates = SqlAlchemyReportTemplateRepository(self.session)
        self.saved_reports = SqlAlchemySavedReportRepository(self.session)
        self.forecasts = SqlAlchemyForecastRepository(self.session)
        self.kpi_metrics = SqlAlchemyKPIMetricRepository(self.session)
        self.ml_models = SqlAlchemyMLModelRepository(self.session)

        # Instantiate AI Copilot repositories
        self.ai_conversations = SqlAlchemyAIConversationRepository(self.session)
        self.prompts = SqlAlchemyPromptTemplateRepository(self.session)
        self.approvals = SqlAlchemyActionApprovalRepository(self.session)
        self.ai_observability = SqlAlchemyAIObservabilityRepository(self.session)

    async def __aenter__(self) -> "SqlAlchemyUnitOfWork":
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type is not None:
            await self.rollback()

    async def commit(self) -> None:
        """Commit transaction changes to database."""
        await self.session.commit()

    async def rollback(self) -> None:
        """Rollback session operations on failure."""
        await self.session.rollback()
