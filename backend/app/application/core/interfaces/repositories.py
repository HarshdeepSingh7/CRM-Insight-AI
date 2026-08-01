import uuid
from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.customer.entities import Customer
from app.domain.customer.specifications import BaseSpecification
from app.domain.security.entities import User, Role
from app.domain.crm.entities import Company, Contact, CustomerAddress, Activity, Attachment, CustomerNote
from app.domain.sales.entities import Pipeline, DealStage, Deal, Lead, Product, Order, Invoice, Payment
from app.domain.support.entities import SupportTicket, TicketReply, KBArticle, EmailLog, CustomerSuccessHealth
from app.domain.analytics.entities import ReportTemplate, SavedReport, ForecastModel, KPIMetric, MLModelMetadata
from app.domain.ai.entities import AIConversation, AIChatMessage, PromptTemplate, ActionApproval, AIObservabilityLog


class IRepository(ABC):
    """Generic repository port interface."""
    pass


class ICustomerRepository(IRepository):
    """Interface port defining Customer entity data operations."""

    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, customer_uuid: uuid.UUID) -> Optional[Customer]:
        pass

    @abstractmethod
    async def list_by_specification(
        self, tenant_id: int, spec: BaseSpecification, skip: int = 0, limit: int = 100
    ) -> List[Customer]:
        pass

    @abstractmethod
    async def add(self, customer: Customer) -> Customer:
        pass

    @abstractmethod
    async def remove(self, customer: Customer) -> None:
        pass


class IUserRepository(IRepository):
    """Interface port defining User entity data operations."""

    @abstractmethod
    async def get_by_uuid(self, record_uuid: uuid.UUID) -> Optional[User]:
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    async def add(self, user: User) -> User:
        pass

    @abstractmethod
    async def remove(self, user: User) -> None:
        pass


class IRoleRepository(IRepository):
    """Interface port defining Role entity data operations."""

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[Role]:
        pass

    @abstractmethod
    async def get_by_name(self, name: str) -> Optional[Role]:
        pass

    @abstractmethod
    async def add(self, role: Role) -> Role:
        pass


class ICompanyRepository(IRepository):
    """Interface port defining Company entity data operations."""

    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, company_uuid: uuid.UUID) -> Optional[Company]:
        pass

    @abstractmethod
    async def search(self, tenant_id: int, query: str, skip: int = 0, limit: int = 100) -> List[Company]:
        pass

    @abstractmethod
    async def add(self, company: Company) -> Company:
        pass

    @abstractmethod
    async def remove(self, company: Company) -> None:
        pass


class IContactRepository(IRepository):
    """Interface port defining Contact entity data operations."""

    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, contact_uuid: uuid.UUID) -> Optional[Contact]:
        pass

    @abstractmethod
    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[Contact]:
        pass

    @abstractmethod
    async def add(self, contact: Contact) -> Contact:
        pass

    @abstractmethod
    async def remove(self, contact: Contact) -> None:
        pass


class IAddressRepository(IRepository):
    """Interface port defining CustomerAddress entity data operations."""

    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, address_uuid: uuid.UUID) -> Optional[CustomerAddress]:
        pass

    @abstractmethod
    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[CustomerAddress]:
        pass

    @abstractmethod
    async def add(self, address: CustomerAddress) -> CustomerAddress:
        pass

    @abstractmethod
    async def remove(self, address: CustomerAddress) -> None:
        pass


class IActivityRepository(IRepository):
    """Interface port defining Activity entity timeline operations."""

    @abstractmethod
    async def list_timeline(self, tenant_id: int, customer_id: int, limit: int = 50) -> List[Activity]:
        pass

    @abstractmethod
    async def add(self, activity: Activity) -> Activity:
        pass


class IAttachmentRepository(IRepository):
    """Interface port defining Attachment upload mappings."""

    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, attachment_uuid: uuid.UUID) -> Optional[Attachment]:
        pass

    @abstractmethod
    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[Attachment]:
        pass

    @abstractmethod
    async def add(self, attachment: Attachment) -> Attachment:
        pass

    @abstractmethod
    async def remove(self, attachment: Attachment) -> None:
        pass


class INoteRepository(IRepository):
    """Interface port defining CustomerNote operations."""

    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, note_uuid: uuid.UUID) -> Optional[CustomerNote]:
        pass

    @abstractmethod
    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[CustomerNote]:
        pass

    @abstractmethod
    async def add(self, note: CustomerNote) -> CustomerNote:
        pass

    @abstractmethod
    async def remove(self, note: CustomerNote) -> None:
        pass


# =========================================================================
# MODULE 4: ENTERPRISE SALES ENGINE PORT INTERFACES
# =========================================================================

class IPipelineRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, pipeline_uuid: uuid.UUID) -> Optional[Pipeline]:
        pass

    @abstractmethod
    async def list_all(self, tenant_id: int) -> List[Pipeline]:
        pass

    @abstractmethod
    async def add(self, pipeline: Pipeline) -> Pipeline:
        pass


class IDealRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, deal_uuid: uuid.UUID) -> Optional[Deal]:
        pass

    @abstractmethod
    async def list_by_stage(self, tenant_id: int, stage_id: int) -> List[Deal]:
        pass

    @abstractmethod
    async def add(self, deal: Deal) -> Deal:
        pass


class ILeadRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, lead_uuid: uuid.UUID) -> Optional[Lead]:
        pass

    @abstractmethod
    async def list_unassigned(self, tenant_id: int) -> List[Lead]:
        pass

    @abstractmethod
    async def add(self, lead: Lead) -> Lead:
        pass


class IProductRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, product_uuid: uuid.UUID) -> Optional[Product]:
        pass

    @abstractmethod
    async def add(self, product: Product) -> Product:
        pass


class IOrderRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, order_uuid: uuid.UUID) -> Optional[Order]:
        pass

    @abstractmethod
    async def add(self, order: Order) -> Order:
        pass


class IInvoiceRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, invoice_uuid: uuid.UUID) -> Optional[Invoice]:
        pass

    @abstractmethod
    async def add(self, invoice: Invoice) -> Invoice:
        pass


class IPaymentRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, payment_uuid: uuid.UUID) -> Optional[Payment]:
        pass

    @abstractmethod
    async def add(self, payment: Payment) -> Payment:
        pass


# =========================================================================
# MODULE 5: CUSTOMER SUCCESS, COMMUNICATIONS & SUPPORT PORTS
# =========================================================================

class ITicketRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, ticket_uuid: uuid.UUID) -> Optional[SupportTicket]:
        pass

    @abstractmethod
    async def list_active(self, tenant_id: int, skip: int = 0, limit: int = 100) -> List[SupportTicket]:
        pass

    @abstractmethod
    async def add(self, ticket: SupportTicket) -> SupportTicket:
        pass


class ITicketReplyRepository(IRepository):
    @abstractmethod
    async def list_by_ticket_id(self, tenant_id: int, ticket_id: int) -> List[TicketReply]:
        pass

    @abstractmethod
    async def add(self, reply: TicketReply) -> TicketReply:
        pass


class IKBArticleRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, article_uuid: uuid.UUID) -> Optional[KBArticle]:
        pass

    @abstractmethod
    async def search(self, tenant_id: int, query: str, skip: int = 0, limit: int = 100) -> List[KBArticle]:
        pass

    @abstractmethod
    async def add(self, article: KBArticle) -> KBArticle:
        pass


class IEmailLogRepository(IRepository):
    @abstractmethod
    async def list_queued(self, tenant_id: int) -> List[EmailLog]:
        pass

    @abstractmethod
    async def add(self, log: EmailLog) -> EmailLog:
        pass


class ICustomerHealthRepository(IRepository):
    @abstractmethod
    async def get_by_customer_id(self, tenant_id: int, customer_id: int) -> Optional[CustomerSuccessHealth]:
        pass

    @abstractmethod
    async def add(self, health: CustomerSuccessHealth) -> CustomerSuccessHealth:
        pass


# =========================================================================
# MODULE 6: BUSINESS INTELLIGENCE & FORECASTING PORT INTERFACES
# =========================================================================

class IReportTemplateRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, template_uuid: uuid.UUID) -> Optional[ReportTemplate]:
        pass

    @abstractmethod
    async def list_templates(self, tenant_id: int) -> List[ReportTemplate]:
        pass

    @abstractmethod
    async def add(self, template: ReportTemplate) -> ReportTemplate:
        pass


class ISavedReportRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, report_uuid: uuid.UUID) -> Optional[SavedReport]:
        pass

    @abstractmethod
    async def list_saved(self, tenant_id: int) -> List[SavedReport]:
        pass

    @abstractmethod
    async def add(self, report: SavedReport) -> SavedReport:
        pass


class IForecastRepository(IRepository):
    @abstractmethod
    async def list_forecasts(self, tenant_id: int, skip: int = 0, limit: int = 100) -> List[ForecastModel]:
        pass

    @abstractmethod
    async def add(self, forecast: ForecastModel) -> ForecastModel:
        pass


class IKPIMetricRepository(IRepository):
    @abstractmethod
    async def list_metrics(self, tenant_id: int) -> List[KPIMetric]:
        pass

    @abstractmethod
    async def add(self, metric: KPIMetric) -> KPIMetric:
        pass


class IMLModelRepository(IRepository):
    @abstractmethod
    async def get_by_name(self, tenant_id: int, model_name: str) -> Optional[MLModelMetadata]:
        pass

    @abstractmethod
    async def add(self, model: MLModelMetadata) -> MLModelMetadata:
        pass


# =========================================================================
# MODULE 7: ENTERPRISE AI BUSINESS COPILOT PORT INTERFACES
# =========================================================================

class IAIConversationRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, conversation_uuid: uuid.UUID) -> Optional[AIConversation]:
        pass

    @abstractmethod
    async def list_by_user(self, tenant_id: int, user_id: int) -> List[AIConversation]:
        pass

    @abstractmethod
    async def add(self, conversation: AIConversation) -> AIConversation:
        pass


class IPromptTemplateRepository(IRepository):
    @abstractmethod
    async def get_by_name(self, tenant_id: int, name: str) -> Optional[PromptTemplate]:
        pass

    @abstractmethod
    async def add(self, template: PromptTemplate) -> PromptTemplate:
        pass


class IActionApprovalRepository(IRepository):
    @abstractmethod
    async def get_by_uuid(self, tenant_id: int, approval_uuid: uuid.UUID) -> Optional[ActionApproval]:
        pass

    @abstractmethod
    async def list_pending(self, tenant_id: int) -> List[ActionApproval]:
        pass

    @abstractmethod
    async def add(self, approval: ActionApproval) -> ActionApproval:
        pass


class IAIObservabilityRepository(IRepository):
    @abstractmethod
    async def add(self, log: AIObservabilityLog) -> AIObservabilityLog:
        pass
