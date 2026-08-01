import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import (
    ICompanyRepository,
    IContactRepository,
    IAddressRepository,
    IActivityRepository,
    IAttachmentRepository,
    INoteRepository
)
from app.domain.crm.entities import Company, Contact, CustomerAddress, Activity, Attachment, CustomerNote


class SqlAlchemyCompanyRepository(ICompanyRepository):
    """SQLAlchemy implementation of Company repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, company_uuid: uuid.UUID) -> Optional[Company]:
        """Fetch active Company strictly within tenant boundary."""
        stmt = select(Company).where(
            and_(
                Company.tenant_id == tenant_id,
                Company.uuid == company_uuid,
                Company.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search(self, tenant_id: int, query: str, skip: int = 0, limit: int = 100) -> List[Company]:
        """Full-text search matching name or industry patterns within tenant."""
        pattern = f"%{query}%"
        stmt = (
            select(Company)
            .where(
                and_(
                    Company.tenant_id == tenant_id,
                    Company.deleted_at == None,
                    or_(
                        Company.name.ilike(pattern),
                        Company.industry.ilike(pattern)
                    )
                )
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, company: Company) -> Company:
        """Add new Company to db context."""
        self.session.add(company)
        return company

    async def remove(self, company: Company) -> None:
        """Soft delete Company."""
        company.deleted_at = datetime.utcnow()
        company.status = "deleted"
        self.session.add(company)


class SqlAlchemyContactRepository(IContactRepository):
    """SQLAlchemy implementation of Contact repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, contact_uuid: uuid.UUID) -> Optional[Contact]:
        stmt = select(Contact).where(
            and_(
                Contact.tenant_id == tenant_id,
                Contact.uuid == contact_uuid,
                Contact.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[Contact]:
        stmt = select(Contact).where(
            and_(
                Contact.tenant_id == tenant_id,
                Contact.customer_id == customer_id,
                Contact.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, contact: Contact) -> Contact:
        self.session.add(contact)
        return contact

    async def remove(self, contact: Contact) -> None:
        contact.deleted_at = datetime.utcnow()
        contact.status = "deleted"
        self.session.add(contact)


class SqlAlchemyAddressRepository(IAddressRepository):
    """SQLAlchemy implementation of CustomerAddress repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, address_uuid: uuid.UUID) -> Optional[CustomerAddress]:
        stmt = select(CustomerAddress).where(
            and_(
                CustomerAddress.tenant_id == tenant_id,
                CustomerAddress.uuid == address_uuid,
                CustomerAddress.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[CustomerAddress]:
        stmt = select(CustomerAddress).where(
            and_(
                CustomerAddress.tenant_id == tenant_id,
                CustomerAddress.customer_id == customer_id,
                CustomerAddress.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, address: CustomerAddress) -> CustomerAddress:
        self.session.add(address)
        return address

    async def remove(self, address: CustomerAddress) -> None:
        address.deleted_at = datetime.utcnow()
        address.status = "deleted"
        self.session.add(address)


class SqlAlchemyActivityRepository(IActivityRepository):
    """SQLAlchemy implementation of Activity repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_timeline(self, tenant_id: int, customer_id: int, limit: int = 50) -> List[Activity]:
        """Fetch customer activity log timeline sorted chronologically (newest first)."""
        stmt = (
            select(Activity)
            .where(
                and_(
                    Activity.tenant_id == tenant_id,
                    Activity.customer_id == customer_id,
                    Activity.deleted_at == None
                )
            )
            .order_on(desc(Activity.created_at))  # Chronological timeline sorting
            .limit(limit)
        )
        # Note: If `order_on` throws an attribute warning, we use `order_by` instead:
        stmt = (
            select(Activity)
            .where(
                and_(
                    Activity.tenant_id == tenant_id,
                    Activity.customer_id == customer_id,
                    Activity.deleted_at == None
                )
            )
            .order_by(desc(Activity.created_at))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, activity: Activity) -> Activity:
        self.session.add(activity)
        return activity


class SqlAlchemyAttachmentRepository(IAttachmentRepository):
    """SQLAlchemy implementation of Attachment repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, attachment_uuid: uuid.UUID) -> Optional[Attachment]:
        stmt = select(Attachment).where(
            and_(
                Attachment.tenant_id == tenant_id,
                Attachment.uuid == attachment_uuid,
                Attachment.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[Attachment]:
        stmt = select(Attachment).where(
            and_(
                Attachment.tenant_id == tenant_id,
                Attachment.customer_id == customer_id,
                Attachment.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, attachment: Attachment) -> Attachment:
        self.session.add(attachment)
        return attachment

    async def remove(self, attachment: Attachment) -> None:
        attachment.deleted_at = datetime.utcnow()
        attachment.status = "deleted"
        self.session.add(attachment)


class SqlAlchemyNoteRepository(INoteRepository):
    """SQLAlchemy implementation of CustomerNote repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, note_uuid: uuid.UUID) -> Optional[CustomerNote]:
        stmt = select(CustomerNote).where(
            and_(
                CustomerNote.tenant_id == tenant_id,
                CustomerNote.uuid == note_uuid,
                CustomerNote.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_customer_id(self, tenant_id: int, customer_id: int) -> List[CustomerNote]:
        stmt = select(CustomerNote).where(
            and_(
                CustomerNote.tenant_id == tenant_id,
                CustomerNote.customer_id == customer_id,
                CustomerNote.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, note: CustomerNote) -> CustomerNote:
        self.session.add(note)
        return note

    async def remove(self, note: CustomerNote) -> None:
        note.deleted_at = datetime.utcnow()
        note.status = "deleted"
        self.session.add(note)
