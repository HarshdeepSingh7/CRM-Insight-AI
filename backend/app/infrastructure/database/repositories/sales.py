import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import (
    IPipelineRepository,
    IDealRepository,
    ILeadRepository,
    IProductRepository,
    IOrderRepository,
    IInvoiceRepository,
    IPaymentRepository
)
from app.domain.sales.entities import Pipeline, DealStage, Deal, Lead, Product, Order, Invoice, Payment


class SqlAlchemyPipelineRepository(IPipelineRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, pipeline_uuid: uuid.UUID) -> Optional[Pipeline]:
        """Fetch Pipeline, eager loading stages ordered by display_order."""
        stmt = (
            select(Pipeline)
            .options(selectinload(Pipeline.stages))
            .where(
                and_(
                    Pipeline.tenant_id == tenant_id,
                    Pipeline.uuid == pipeline_uuid,
                    Pipeline.deleted_at == None
                )
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all(self, tenant_id: int) -> List[Pipeline]:
        """Fetch all pipelines for a tenant."""
        stmt = (
            select(Pipeline)
            .options(selectinload(Pipeline.stages))
            .where(and_(Pipeline.tenant_id == tenant_id, Pipeline.deleted_at == None))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, pipeline: Pipeline) -> Pipeline:
        self.session.add(pipeline)
        return pipeline


class SqlAlchemyDealRepository(IDealRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, deal_uuid: uuid.UUID) -> Optional[Deal]:
        stmt = (
            select(Deal)
            .options(selectinload(Deal.stage))
            .where(
                and_(
                    Deal.tenant_id == tenant_id,
                    Deal.uuid == deal_uuid,
                    Deal.deleted_at == None
                )
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_stage(self, tenant_id: int, stage_id: int) -> List[Deal]:
        stmt = select(Deal).where(
            and_(
                Deal.tenant_id == tenant_id,
                Deal.stage_id == stage_id,
                Deal.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, deal: Deal) -> Deal:
        self.session.add(deal)
        return deal


class SqlAlchemyLeadRepository(ILeadRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, lead_uuid: uuid.UUID) -> Optional[Lead]:
        stmt = select(Lead).where(
            and_(
                Lead.tenant_id == tenant_id,
                Lead.uuid == lead_uuid,
                Lead.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_unassigned(self, tenant_id: int) -> List[Lead]:
        stmt = select(Lead).where(
            and_(
                Lead.tenant_id == tenant_id,
                Lead.assigned_rep_id == None,
                Lead.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, lead: Lead) -> Lead:
        self.session.add(lead)
        return lead


class SqlAlchemyProductRepository(IProductRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, product_uuid: uuid.UUID) -> Optional[Product]:
        stmt = select(Product).where(
            and_(
                Product.tenant_id == tenant_id,
                Product.uuid == product_uuid,
                Product.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, product: Product) -> Product:
        self.session.add(product)
        return product


class SqlAlchemyOrderRepository(IOrderRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, order_uuid: uuid.UUID) -> Optional[Order]:
        stmt = select(Order).options(selectinload(Order.items)).where(
            and_(
                Order.tenant_id == tenant_id,
                Order.uuid == order_uuid,
                Order.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, order: Order) -> Order:
        self.session.add(order)
        return order


class SqlAlchemyInvoiceRepository(IInvoiceRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, invoice_uuid: uuid.UUID) -> Optional[Invoice]:
        stmt = select(Invoice).where(
            and_(
                Invoice.tenant_id == tenant_id,
                Invoice.uuid == invoice_uuid,
                Invoice.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, invoice: Invoice) -> Invoice:
        self.session.add(invoice)
        return invoice


class SqlAlchemyPaymentRepository(IPaymentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, payment_uuid: uuid.UUID) -> Optional[Payment]:
        stmt = select(Payment).where(
            and_(
                Payment.tenant_id == tenant_id,
                Payment.uuid == payment_uuid,
                Payment.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, payment: Payment) -> Payment:
        self.session.add(payment)
        return payment
