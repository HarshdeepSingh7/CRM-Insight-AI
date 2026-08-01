"""
Domain model registry aggregator.

This module exists only to import the authoritative SQLAlchemy entity definitions
from the domain package and expose them for legacy code paths or metadata registration.
"""

from app.domain.ai.entities import (
    AIChatMessage,
    AIConversation,
    ActionApproval,
    AIObservabilityLog,
    PromptTemplate,
)
from app.domain.analytics.entities import (
    KPIMetric,
    MLModelMetadata,
    ReportTemplate,
    SavedReport,
    ForecastModel,
)
from app.domain.crm.entities import (
    Activity,
    Attachment,
    Company,
    Contact,
    CustomerAddress,
    CustomerNote,
)
from app.domain.customer.entities import Customer
from app.domain.sales.entities import (
    Deal,
    DealStage,
    Invoice,
    Lead,
    Order,
    OrderItem,
    Payment,
    Pipeline,
    Product,
)
from app.domain.security.entities import Permission, Role, User
from app.domain.support.entities import (
    CustomerSuccessHealth,
    EmailLog,
    KBArticle,
    SupportTicket,
    TicketReply,
)
from app.domain.tenant.entities import Organization, Tenant

__all__ = [
    "Permission",
    "Role",
    "User",
    "Customer",
    "Company",
    "Contact",
    "CustomerAddress",
    "Activity",
    "Attachment",
    "CustomerNote",
    "Pipeline",
    "DealStage",
    "Deal",
    "Lead",
    "Product",
    "Order",
    "OrderItem",
    "Invoice",
    "Payment",
    "SupportTicket",
    "TicketReply",
    "KBArticle",
    "EmailLog",
    "CustomerSuccessHealth",
    "AIConversation",
    "AIChatMessage",
    "PromptTemplate",
    "ActionApproval",
    "AIObservabilityLog",
    "ReportTemplate",
    "SavedReport",
    "ForecastModel",
    "KPIMetric",
    "MLModelMetadata",
    "Tenant",
    "Organization",
]
