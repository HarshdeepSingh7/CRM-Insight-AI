import uuid
from typing import Any, List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.schemas.base import ApiResponse
from app.schemas.sales import InvoiceResponse, PaymentResponse, OrderCreate, OrderResponse
from app.application.sales.commands import (
    GenerateInvoiceCommand,
    GenerateInvoiceCommandHandler,
    RecordPaymentCommand,
    RecordPaymentCommandHandler
)

router = APIRouter()


@router.post("/invoices", response_model=ApiResponse[InvoiceResponse], status_code=status.HTTP_201_CREATED)
async def generate_order_invoice(
    payload: GenerateInvoiceCommand,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[InvoiceResponse]:
    """Generates an unpaid invoice from an active purchase order."""
    payload.tenant_id = tenant_id
    uow = SqlAlchemyUnitOfWork(db)
    handler = GenerateInvoiceCommandHandler(uow)
    invoice = await handler.handle(payload)

    return ApiResponse(
        success=True,
        data=InvoiceResponse.model_validate(invoice),
        message="Invoice successfully generated for purchase order."
    )


@router.post("/payments", response_model=ApiResponse[PaymentResponse], status_code=status.HTTP_201_CREATED)
async def record_invoice_payment(
    payload: RecordPaymentCommand,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[PaymentResponse]:
    """Record a new payment transaction against an unpaid invoice."""
    payload.tenant_id = tenant_id
    uow = SqlAlchemyUnitOfWork(db)
    handler = RecordPaymentCommandHandler(uow)
    payment = await handler.handle(payload)

    return ApiResponse(
        success=True,
        data=PaymentResponse.model_validate(payment),
        message="Invoice payment transaction recorded successfully."
    )


@router.get("/invoices", response_model=ApiResponse[List[InvoiceResponse]])
async def list_invoices(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[InvoiceResponse]]:
    """List financial invoices for active tenant."""
    from app.domain.sales.entities import Invoice
    from sqlalchemy import select
    stmt = select(Invoice).where(Invoice.tenant_id == tenant_id)
    result = await db.execute(stmt)
    invoices = list(result.scalars().all())
    return ApiResponse(
        success=True,
        data=[InvoiceResponse.model_validate(i) for i in invoices],
        message="Fetched invoices successfully."
    )


@router.get("/payments", response_model=ApiResponse[List[PaymentResponse]])
async def list_payments(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[PaymentResponse]]:
    """List transaction payments records under active tenant."""
    from app.domain.sales.entities import Payment
    from sqlalchemy import select
    stmt = select(Payment).where(Payment.tenant_id == tenant_id)
    result = await db.execute(stmt)
    payments = list(result.scalars().all())
    return ApiResponse(
        success=True,
        data=[PaymentResponse.model_validate(p) for p in payments],
        message="Fetched transactions successfully."
    )


@router.get("/orders", response_model=ApiResponse[List[OrderResponse]])
async def list_orders(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[OrderResponse]]:
    """List checkout orders tracking win stages."""
    from app.domain.sales.entities import Order
    from sqlalchemy import select
    stmt = select(Order).where(Order.tenant_id == tenant_id)
    result = await db.execute(stmt)
    orders = list(result.scalars().all())
    return ApiResponse(
        success=True,
        data=[OrderResponse.model_validate(o) for o in orders],
        message="Fetched checkout orders."
    )


@router.post("/orders", response_model=ApiResponse[OrderResponse], status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[OrderResponse]:
    """Create a new checkout order record."""
    from app.domain.sales.entities import Order
    uow = SqlAlchemyUnitOfWork(db)
    async with uow:
        order = Order(
            tenant_id=tenant_id,
            customer_id=payload.customer_id,
            deal_id=payload.deal_id,
            total_amount=payload.total_amount,
            shipping_status="pending"
        )
        await uow.orders.add(order)
        await uow.commit()

    return ApiResponse(
        success=True,
        data=OrderResponse.model_validate(order),
        message="Order checkout logged successfully."
    )

from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from typing import List
from app.schemas.sales import OrderResponse, OrderCreate
