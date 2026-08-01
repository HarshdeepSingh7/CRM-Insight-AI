import uuid
from typing import Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import IUserRepository, IRoleRepository
from app.domain.security.entities import User, Role


class SqlAlchemyUserRepository(IUserRepository):
    """SQLAlchemy implementation of the IUserRepository port."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, record_uuid: uuid.UUID) -> Optional[User]:
        """Fetches active user by UUID, loading role permissions."""
        stmt = select(User).where(and_(User.uuid == record_uuid, User.deleted_at == None))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        """Fetches active user by email address."""
        stmt = select(User).where(and_(User.email == email, User.deleted_at == None))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, user: User) -> User:
        """Add new user entity context to active db session."""
        self.session.add(user)
        return user

    async def remove(self, user: User) -> None:
        """Soft deletes user profile."""
        from datetime import datetime
        user.deleted_at = datetime.utcnow()
        user.status = "deleted"
        self.session.add(user)
        await self.session.flush()


class SqlAlchemyRoleRepository(IRoleRepository):
    """SQLAlchemy implementation of the IRoleRepository port."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, id: int) -> Optional[Role]:
        """Fetch role entity by primary key."""
        stmt = select(Role).where(and_(Role.id == id, Role.deleted_at == None))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Role]:
        """Fetch role entity by unique name value."""
        stmt = select(Role).where(and_(Role.name == name, Role.deleted_at == None))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, role: Role) -> Role:
        """Add new role entity context to active db session."""
        self.session.add(role)
        return role
