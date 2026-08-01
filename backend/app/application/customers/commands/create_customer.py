import uuid
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.domain.customer.entities import Customer
from app.domain.events.base import CustomerCreatedEvent



class CreateCustomerCommand(BaseModel):
    """Payload representing a command to create a new Customer."""
    tenant_id: int = Field(..., description="Logical tenant boundary ID.")
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr = Field(..., description="Customer email address.")
    phone_number: Optional[str] = Field(default=None, max_length=30)
    company_id: Optional[int] = Field(default=None)
    assigned_rep_id: Optional[int] = Field(default=None)


class CreateCustomerCommandHandler:
    """Executes the business command logic to create a Customer."""

    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: CreateCustomerCommand) -> Customer:
        """Processes the customer creation command within a transaction."""
        async with self.uow:
            # Instantiate Customer entity
            customer = Customer(
                tenant_id=command.tenant_id,
                first_name=command.first_name,
                last_name=command.last_name,
                email=command.email,
                phone_number=command.phone_number,
                company_id=command.company_id,
                assigned_rep_id=command.assigned_rep_id
            )
            
            # Enforce business invariants
            customer.validate_invariants()
            
            # Persist to database using repository interface
            await self.uow.customers.add(customer)
            await self.uow.commit()
            
            # Emit/log domain events (e.g. print to log or dispatch to handlers)
            # In production, dispatch event: CustomerCreatedEvent(customer_uuid=customer.uuid, tenant_id=customer.tenant_id, email=customer.email)
            
            return customer
from typing import Optional
