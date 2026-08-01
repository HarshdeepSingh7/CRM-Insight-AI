import uuid
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, Field
from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.domain.support.entities import SupportTicket, TicketReply, CustomerSuccessHealth
from app.domain.crm.entities import Activity
from app.core.exceptions import ValidationError, NotFoundError


# =========================================================================
# SUPPORT TICKET COMMANDS
# =========================================================================

class CreateTicketCommand(BaseModel):
    tenant_id: int
    customer_id: int
    subject: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    priority: str = Field(default="medium") # low, medium, high, critical


class CreateTicketCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: CreateTicketCommand) -> SupportTicket:
        async with self.uow:
            # Determine SLA target date based on priority parameters
            now = datetime.utcnow()
            if command.priority == "critical":
                sla_due = now + timedelta(hours=4)
            elif command.priority == "high":
                sla_due = now + timedelta(hours=24)
            elif command.priority == "medium":
                sla_due = now + timedelta(days=3)
            else:
                sla_due = now + timedelta(days=7)

            ticket = SupportTicket(
                tenant_id=command.tenant_id,
                customer_id=command.customer_id,
                subject=command.subject,
                description=command.description,
                priority=command.priority,
                status="open",
                sla_due_at=sla_due
            )
            ticket.validate_invariants()
            await self.uow.tickets.add(ticket)
            await self.uow.session.flush()

            # Automatically log to customer activity timeline
            timeline_log = Activity(
                tenant_id=command.tenant_id,
                customer_id=command.customer_id,
                user_id=1,  # System User
                activity_type="Support",
                subject=f"Support Ticket Opened: {command.subject}",
                notes=f"New ticket registered under priority '{command.priority}'. SLA Resolution due at: {sla_due.isoformat()}.",
                completed_at=now
            )
            await self.uow.activities.add(timeline_log)
            
            await self.uow.commit()
            return ticket


class SubmitTicketReplyCommand(BaseModel):
    tenant_id: int
    ticket_uuid: uuid.UUID = Field(..., description="UUID of target ticket.")
    user_id: Optional[int] = Field(default=None, description="Author user ID (null for customer).")
    message: str = Field(..., min_length=1)
    is_public: bool = Field(default=True)


class SubmitTicketReplyCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: SubmitTicketReplyCommand) -> TicketReply:
        async with self.uow:
            ticket = await self.uow.tickets.get_by_uuid(tenant_id=command.tenant_id, ticket_uuid=command.ticket_uuid)
            if not ticket:
                raise NotFoundError(resource_name="SupportTicket", identifier=command.ticket_uuid)

            # Record Reply
            reply = TicketReply(
                tenant_id=command.tenant_id,
                ticket_id=ticket.id,
                user_id=command.user_id,
                message=command.message,
                is_public=command.is_public
            )
            await self.uow.ticket_replies.add(reply)

            # Auto transition status to 'in_progress' if an agent replies
            if command.user_id and ticket.status == "open":
                ticket.status = "in_progress"
                self.uow.session.add(ticket)

            # Log to customer activity timeline if public
            if command.is_public:
                timeline_log = Activity(
                    tenant_id=command.tenant_id,
                    customer_id=ticket.customer_id,
                    user_id=command.user_id or 1,
                    activity_type="Support",
                    subject=f"Reply Added to Ticket: {ticket.subject}",
                    notes=f"Public reply submitted on ticket UUID '{ticket.uuid}'. Message preview: {command.message[:100]}...",
                    completed_at=datetime.utcnow()
                )
                await self.uow.activities.add(timeline_log)

            await self.uow.commit()
            return reply


# =========================================================================
# CUSTOMER SUCCESS HEALTH COMMANDS
# =========================================================================

class UpdateHealthScoreCommand(BaseModel):
    tenant_id: int
    customer_id: int
    health_score: int = Field(..., ge=0, le=100)
    engagement_score: int = Field(..., ge=0, le=100)
    subscription_status: str = Field(default="active")


class UpdateHealthScoreCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: UpdateHealthScoreCommand) -> CustomerSuccessHealth:
        async with self.uow:
            health = await self.uow.customer_health.get_by_customer_id(tenant_id=command.tenant_id, customer_id=command.customer_id)
            
            if not health:
                # Create default profile
                health = CustomerSuccessHealth(
                    tenant_id=command.tenant_id,
                    customer_id=command.customer_id,
                    health_score=command.health_score,
                    engagement_score=command.engagement_score,
                    subscription_status=command.subscription_status
                )
                health.validate_invariants()
                await self.uow.customer_health.add(health)
            else:
                # Update existing profile
                health.health_score = command.health_score
                health.engagement_score = command.engagement_score
                health.subscription_status = command.subscription_status
                health.validate_invariants()
                self.uow.session.add(health)

            await self.uow.commit()
            return health
