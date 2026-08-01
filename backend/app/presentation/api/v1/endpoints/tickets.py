import uuid
from typing import List, Any
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.support import TicketCreate, TicketResponse, ReplyCreate, ReplyResponse
from app.application.support.commands import (
    CreateTicketCommand,
    CreateTicketCommandHandler,
    SubmitTicketReplyCommand,
    SubmitTicketReplyCommandHandler
)

router = APIRouter()


@router.post("", response_model=ApiResponse[TicketResponse], status_code=status.HTTP_201_CREATED)
async def create_support_ticket(
    payload: TicketCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[TicketResponse]:
    """Open a new customer support ticket, automatically calculating SLA limits."""
    uow = SqlAlchemyUnitOfWork(db)
    command = CreateTicketCommand(
        tenant_id=tenant_id,
        customer_id=payload.customer_id,
        subject=payload.subject,
        description=payload.description,
        priority=payload.priority
    )
    handler = CreateTicketCommandHandler(uow)
    ticket = await handler.handle(command)

    return ApiResponse(
        success=True,
        data=TicketResponse.model_validate(ticket),
        message="Created new support ticket."
    )


@router.get("", response_model=ApiResponse[List[TicketResponse]])
async def list_active_tickets(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[TicketResponse]]:
    """List active help desk tickets under the tenant boundary."""
    uow = SqlAlchemyUnitOfWork(db)
    tickets = await uow.tickets.list_active(tenant_id=tenant_id, skip=skip, limit=limit)

    return ApiResponse(
        success=True,
        data=[TicketResponse.model_validate(t) for t in tickets],
        message="Fetched active ticket queue."
    )


@router.get("/{ticket_uuid}", response_model=ApiResponse[TicketResponse])
async def get_support_ticket(
    ticket_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[TicketResponse]:
    """Fetch details of a single support ticket by its UUID, including reply logs."""
    uow = SqlAlchemyUnitOfWork(db)
    ticket = await uow.tickets.get_by_uuid(tenant_id=tenant_id, ticket_uuid=ticket_uuid)
    if not ticket:
        raise NotFoundError(resource_name="SupportTicket", identifier=ticket_uuid)

    return ApiResponse(
        success=True,
        data=TicketResponse.model_validate(ticket),
        message="Fetched support ticket."
    )


@router.put("/{ticket_uuid}", response_model=ApiResponse[TicketResponse])
async def update_support_ticket(
    ticket_uuid: uuid.UUID,
    status_str: str,
    assigned_user_id: int = Query(default=None),
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[TicketResponse]:
    """Transition a support ticket status or override agent assignment."""
    uow = SqlAlchemyUnitOfWork(db)
    ticket = await uow.tickets.get_by_uuid(tenant_id=tenant_id, ticket_uuid=ticket_uuid)
    if not ticket:
        raise NotFoundError(resource_name="SupportTicket", identifier=ticket_uuid)

    ticket.status = status_str
    if assigned_user_id:
        ticket.assigned_agent_id = assigned_user_id
        
    db.add(ticket)
    await uow.commit()

    return ApiResponse(
        success=True,
        data=TicketResponse.model_validate(ticket),
        message="Support ticket updated successfully."
    )


@router.post("/{ticket_uuid}/replies", response_model=ApiResponse[ReplyResponse], status_code=status.HTTP_201_CREATED)
async def submit_ticket_reply(
    ticket_uuid: uuid.UUID,
    payload: ReplyCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[ReplyResponse]:
    """Submit a reply update (agent public response or internal notes) on a ticket."""
    uow = SqlAlchemyUnitOfWork(db)
    command = SubmitTicketReplyCommand(
        tenant_id=tenant_id,
        ticket_uuid=ticket_uuid,
        user_id=current_user.id,
        message=payload.message,
        is_public=payload.is_public
    )
    handler = SubmitTicketReplyCommandHandler(uow)
    reply = await handler.handle(command)

    return ApiResponse(
        success=True,
        data=ReplyResponse.model_validate(reply),
        message="Submitted ticket reply update."
    )
