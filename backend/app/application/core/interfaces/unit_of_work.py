from abc import ABC, abstractmethod
from typing import Any

from app.application.core.interfaces.repositories import (
    ICustomerRepository,
    IUserRepository,
    IRoleRepository,
    ICompanyRepository,
    IContactRepository,
    IAddressRepository,
    IActivityRepository,
    IAttachmentRepository,
    INoteRepository,
    IPipelineRepository,
    IDealRepository,
    ILeadRepository,
    IProductRepository,
    IOrderRepository,
    IInvoiceRepository,
    IPaymentRepository,
    ITicketRepository,
    ITicketReplyRepository,
    IKBArticleRepository,
    IEmailLogRepository,
    ICustomerHealthRepository,
    IReportTemplateRepository,
    ISavedReportRepository,
    IForecastRepository,
    IKPIMetricRepository,
    IMLModelRepository,
    IAIConversationRepository,
    IPromptTemplateRepository,
    IActionApprovalRepository,
    IAIObservabilityRepository
)


class IUnitOfWork(ABC):
    """Abstract interface defining the Unit of Work pattern ports."""

    customers: ICustomerRepository
    users: IUserRepository
    roles: IRoleRepository
    companies: ICompanyRepository
    contacts: IContactRepository
    addresses: IAddressRepository
    activities: IActivityRepository
    attachments: IAttachmentRepository
    notes: INoteRepository
    
    # Sales Engine
    pipelines: IPipelineRepository
    deals: IDealRepository
    leads: ILeadRepository
    products: IProductRepository
    orders: IOrderRepository
    invoices: IInvoiceRepository
    payments: IPaymentRepository

    # Support & Success Platform
    tickets: ITicketRepository
    ticket_replies: ITicketReplyRepository
    kb_articles: IKBArticleRepository
    emails: IEmailLogRepository
    customer_health: ICustomerHealthRepository

    # Business Intelligence & Forecasting
    report_templates: IReportTemplateRepository
    saved_reports: ISavedReportRepository
    forecasts: IForecastRepository
    kpi_metrics: IKPIMetricRepository
    ml_models: IMLModelRepository

    # Enterprise AI Business Copilot
    ai_conversations: IAIConversationRepository
    prompts: IPromptTemplateRepository
    approvals: IActionApprovalRepository
    ai_observability: IAIObservabilityRepository

    @abstractmethod
    async def __aenter__(self) -> "IUnitOfWork":
        pass

    @abstractmethod
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        pass

    @abstractmethod
    async def commit(self) -> None:
        """Commit transaction operations atomically."""
        pass

    @abstractmethod
    async def rollback(self) -> None:
        """Rollback current transaction operations."""
        pass
