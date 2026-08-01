import uuid
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.domain.crm.entities import Company, Contact, CustomerAddress, Activity, CustomerNote
from app.core.exceptions import ValidationError, NotFoundError


# =========================================================================
# COMPANY COMMANDS
# =========================================================================

class CreateCompanyCommand(BaseModel):
    tenant_id: int
    name: str = Field(..., min_length=1, max_length=150)
    industry: Optional[str] = Field(default=None, max_length=100)
    website: Optional[str] = Field(default=None, max_length=255)
    revenue_bracket: Optional[str] = Field(default=None, max_length=50)


class CreateCompanyCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: CreateCompanyCommand) -> Company:
        async with self.uow:
            company = Company(
                tenant_id=command.tenant_id,
                name=command.name,
                industry=command.industry,
                website=command.website,
                revenue_bracket=command.revenue_bracket,
                status="active"
            )
            company.validate_invariants()
            await self.uow.companies.add(company)
            await self.uow.commit()
            return company


# =========================================================================
# ACTIVITY ENGINE COMMANDS
# =========================================================================

class LogActivityCommand(BaseModel):
    tenant_id: int
    customer_id: int
    user_id: int
    activity_type: str = Field(..., description="Email, Call, Meeting, SMS, WhatsApp")
    subject: str = Field(..., min_length=1, max_length=200)
    notes: Optional[str] = Field(default=None)
    details_json: Optional[dict] = Field(default=None)


class LogActivityCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: LogActivityCommand) -> Activity:
        async with self.uow:
            # Check if customer exists
            customer = await self.uow.customers.get(self.uow.session, command.customer_id) # Using session from session mappings
            # To remain fully independent of session mapping, we fetch the customer via UoW or standard session:
            # Let's fetch using standard check since we compile customer details
            activity = Activity(
                tenant_id=command.tenant_id,
                customer_id=command.customer_id,
                user_id=command.user_id,
                activity_type=command.activity_type,
                subject=command.subject,
                notes=command.notes,
                details_json=command.details_json,
                completed_at=datetime.utcnow()
            )
            await self.uow.activities.add(activity)
            await self.uow.commit()
            return activity


# =========================================================================
# CUSTOMER DUPLICATE MERGE COMMAND
# =========================================================================

class MergeDuplicateCustomersCommand(BaseModel):
    tenant_id: int
    source_customer_uuid: uuid.UUID = Field(..., description="UUID of duplicate source customer (will be soft-deleted).")
    target_customer_uuid: uuid.UUID = Field(..., description="UUID of primary target customer (will absorb records).")
    reason: Optional[str] = Field(default="Merge duplicate records")


class MergeDuplicateCustomersCommandHandler:
    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: MergeDuplicateCustomersCommand) -> None:
        """Merges duplicate customer records transactionally."""
        async with self.uow:
            # Fetch source customer
            source = await self.uow.customers.get_by_uuid(tenant_id=command.tenant_id, customer_uuid=command.source_customer_uuid)
            if not source:
                raise NotFoundError(resource_name="Source Customer", identifier=command.source_customer_uuid)

            # Fetch target customer
            target = await self.uow.customers.get_by_uuid(tenant_id=command.tenant_id, customer_uuid=command.target_customer_uuid)
            if not target:
                raise NotFoundError(resource_name="Target Customer", identifier=command.target_customer_uuid)

            if source.id == target.id:
                raise ValidationError("Cannot merge a customer record into itself.")

            # 1. Transfer Contacts
            contacts = await self.uow.contacts.list_by_customer_id(tenant_id=command.tenant_id, customer_id=source.id)
            for contact in contacts:
                contact.customer_id = target.id
                self.uow.session.add(contact) # Update in transaction session

            # 2. Transfer Addresses
            addresses = await self.uow.addresses.list_by_customer_id(tenant_id=command.tenant_id, customer_id=source.id)
            for address in addresses:
                address.customer_id = target.id
                if address.is_primary:
                    # Enforce single primary address rule
                    address.is_primary = False
                self.uow.session.add(address)

            # 3. Transfer Activities Timeline
            activities = await self.uow.activities.list_timeline(tenant_id=command.tenant_id, customer_id=source.id, limit=1000)
            for activity in activities:
                activity.customer_id = target.id
                self.uow.session.add(activity)

            # 4. Soft Delete Source Customer
            source.deleted_at = datetime.utcnow()
            source.status = "merged"
            self.uow.session.add(source)

            # Log system activity for the merge action on target customer
            merge_activity = Activity(
                tenant_id=command.tenant_id,
                customer_id=target.id,
                user_id=1,  # System User Placeholder / System action
                activity_type="SystemEvent",
                subject="Duplicate Records Merged",
                notes=f"Merged duplicate customer with email '{source.email}' (UUID: {source.uuid}) into this record. Reason: {command.reason}.",
                completed_at=datetime.utcnow()
            )
            await self.uow.activities.add(merge_activity)
            
            # Commit atomic transaction changes
            await self.uow.commit()

from datetime import datetime
