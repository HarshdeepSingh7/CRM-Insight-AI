import uuid
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field
from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.domain.customer.entities import Customer
from app.domain.sales.entities import Deal, Lead, Invoice, Payment, Order
from app.domain.crm.entities import Activity
from app.core.exceptions import ValidationError, NotFoundError


# =========================================================================
# LEAD CONVERSION COMMAND
# =========================================================================

class ConvertLeadCommand(BaseModel):
    tenant_id: int
    lead_uuid: uuid.UUID = Field(..., description="UUID of Lead to qualify and convert.")
    assigned_rep_id: Optional[int] = Field(default=None, description="Overrides lead rep assignment.")


class ConvertLeadCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: ConvertLeadCommand) -> Customer:
        async with self.uow:
            lead = await self.uow.leads.get_by_uuid(tenant_id=command.tenant_id, lead_uuid=command.lead_uuid)
            if not lead:
                raise NotFoundError(resource_name="Lead", identifier=command.lead_uuid)
            
            if lead.status == "converted":
                raise ValidationError("This lead has already been converted.")

            # 1. Create new Customer profile from Lead details
            customer = Customer(
                tenant_id=command.tenant_id,
                first_name=lead.first_name,
                last_name=lead.last_name,
                email=lead.email,
                phone_number=lead.phone_number,
                assigned_rep_id=command.assigned_rep_id or lead.assigned_rep_id,
                status="active"
            )
            customer.validate_invariants()
            await self.uow.customers.add(customer)
            
            # Flush to database session to populate customer primary key ID
            await self.uow.session.flush()

            # 2. Update Lead conversion status pointers
            lead.status = "converted"
            lead.converted_customer_id = customer.id
            self.uow.session.add(lead)

            # 3. Log conversion SystemEvent to Customer activity feed
            conversion_log = Activity(
                tenant_id=command.tenant_id,
                customer_id=customer.id,
                user_id=command.assigned_rep_id or lead.assigned_rep_id or 1,
                activity_type="SystemEvent",
                subject="Lead Converted to Customer",
                notes=f"Converted from Lead profile. Lead source ID: {lead.lead_source_id}.",
                completed_at=datetime.utcnow()
            )
            await self.uow.activities.add(conversion_log)
            
            # Commit atomic transaction changes
            await self.uow.commit()
            
            return customer


# =========================================================================
# DEAL PIPELINE STAGE TRANSITION COMMAND
# =========================================================================

class TransitionDealStageCommand(BaseModel):
    tenant_id: int
    deal_uuid: uuid.UUID = Field(..., description="UUID of Deal opportunity.")
    target_stage_uuid: uuid.UUID = Field(..., description="UUID of pipeline stage target.")
    won_reason: Optional[str] = Field(default=None)
    lost_reason: Optional[str] = Field(default=None)


class TransitionDealStageCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: TransitionDealStageCommand) -> Deal:
        async with self.uow:
            deal = await self.uow.deals.get_by_uuid(tenant_id=command.tenant_id, deal_uuid=command.deal_uuid)
            if not deal:
                raise NotFoundError(resource_name="Deal", identifier=command.deal_uuid)

            # Fetch pipeline stage to resolve probability
            # We fetch using standard session query to resolve stage UUID
            from app.domain.sales.entities import DealStage
            from sqlalchemy import select, and_
            stmt = select(DealStage).where(
                and_(
                    DealStage.tenant_id == command.tenant_id,
                    DealStage.uuid == command.target_stage_uuid,
                    DealStage.deleted_at == None
                )
            )
            result = await self.uow.session.execute(stmt)
            stage = result.scalar_one_or_none()
            if not stage:
                raise NotFoundError(resource_name="DealStage", identifier=command.target_stage_uuid)

            # Audit stage change
            old_stage_id = deal.stage_id
            
            # Move Deal Stage
            deal.stage_id = stage.id
            deal.win_probability = stage.probability
            
            # Handle close stage statuses
            if stage.stage_name == "Closed Won":
                deal.status = "won"
                deal.actual_close_date = date.today()
                deal.won_reason = command.won_reason
            elif stage.stage_name == "Closed Lost":
                deal.status = "lost"
                deal.actual_close_date = date.today()
                deal.lost_reason = command.lost_reason
            else:
                deal.status = "open"

            deal.validate_invariants()
            self.uow.session.add(deal)

            # Log transition to timeline activity logs
            transition_activity = Activity(
                tenant_id=command.tenant_id,
                customer_id=deal.customer_id,
                user_id=deal.assigned_rep_id,
                activity_type="SystemEvent",
                subject=f"Deal Stage Transitioned to {stage.stage_name}",
                notes=f"Deal title '{deal.title}' value ${deal.value} transitioned to {stage.stage_name} (Win Probability: {deal.win_probability}%).",
                completed_at=datetime.utcnow()
            )
            await self.uow.activities.add(transition_activity)

            await self.uow.commit()
            return deal


# =========================================================================
# BILLING & INVOICING COMMANDS
# =========================================================================

class GenerateInvoiceCommand(BaseModel):
    tenant_id: int
    order_uuid: uuid.UUID = Field(..., description="UUID of purchase order.")
    tax_rate: float = Field(default=0.08, description="Tax rate multiplier.")


class GenerateInvoiceCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: GenerateInvoiceCommand) -> Invoice:
        async with self.uow:
            order = await self.uow.orders.get_by_uuid(tenant_id=command.tenant_id, order_uuid=command.order_uuid)
            if not order:
                raise NotFoundError(resource_name="Order", identifier=command.order_uuid)

            # Prevent double invoicing
            from app.domain.sales.entities import Invoice as DbInvoice
            from sqlalchemy import select, and_
            stmt = select(DbInvoice).where(and_(DbInvoice.order_id == order.id, DbInvoice.deleted_at == None))
            res = await self.uow.session.execute(stmt)
            if res.scalar_one_or_none():
                raise ValidationError("Invoice has already been generated for this order.")

            # Calculate billing details
            tax_amount = float(order.total_amount) * command.tax_rate
            amount_due = float(order.total_amount) + tax_amount
            invoice_num = f"INV-{order.id}-{uuid.uuid4().hex[:6].upper()}"

            invoice = Invoice(
                tenant_id=command.tenant_id,
                order_id=order.id,
                invoice_number=invoice_num,
                amount_due=amount_due,
                tax_amount=tax_amount,
                issued_date=date.today(),
                due_date=date.today() + timedelta(days=30),
                status="unpaid"
            )
            await self.uow.invoices.add(invoice)
            await self.uow.commit()
            return invoice


class RecordPaymentCommand(BaseModel):
    tenant_id: int
    invoice_uuid: uuid.UUID = Field(..., description="UUID of target invoice.")
    amount_paid: float = Field(..., gt=0)
    payment_method: str = Field(..., description="credit_card, wire_transfer, ach")
    transaction_reference: Optional[str] = Field(default=None)


class RecordPaymentCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: RecordPaymentCommand) -> Payment:
        async with self.uow:
            invoice = await self.uow.invoices.get_by_uuid(tenant_id=command.tenant_id, invoice_uuid=command.invoice_uuid)
            if not invoice:
                raise NotFoundError(resource_name="Invoice", identifier=command.invoice_uuid)

            # Record Payment
            payment = Payment(
                tenant_id=command.tenant_id,
                invoice_id=invoice.id,
                amount_paid=command.amount_paid,
                payment_method=command.payment_method,
                transaction_reference=command.transaction_reference,
                status="completed"
            )
            await self.uow.payments.add(payment)

            # Update Invoice status based on total paid amount
            from app.domain.sales.entities import Payment as DbPayment
            from sqlalchemy import select, and_, func
            stmt = select(func.sum(DbPayment.amount_paid)).where(
                and_(DbPayment.invoice_id == invoice.id, DbPayment.deleted_at == None)
            )
            res = await self.uow.session.execute(stmt)
            total_paid = float(res.scalar_one() or 0.0) + command.amount_paid

            if total_paid >= float(invoice.amount_due):
                invoice.status = "paid"
            else:
                invoice.status = "partially_paid"

            self.uow.session.add(invoice)
            await self.uow.commit()
            return payment

from datetime import timedelta
