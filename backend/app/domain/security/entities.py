import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, ForeignKey, BigInteger, Column, Table, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

# Many-to-many relationship mapping helper between Roles and Permissions
from sqlalchemy import Integer
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, default=datetime.utcnow)
)


class Permission(Base):
    """Domain Entity representing user permissions."""
    __tablename__ = "permissions"
    
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)


class Role(Base):
    """Domain Entity representing user roles."""
    __tablename__ = "roles"
    
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Many-to-many relationship mapping permissions directly to roles
    permissions: Mapped[List[Permission]] = relationship(
        "Permission", secondary=role_permissions, lazy="selectin"
    )
    users: Mapped[List["User"]] = relationship("User", back_populates="role")


class User(Base):
    """Domain Entity representing active system users."""
    __tablename__ = "users"
    
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    
    # Generated active email column to support unique index checks on soft deletes
    active_email: Mapped[Optional[str]] = mapped_column(
        String(150), nullable=True, server_default=None, insert_default=None
    )
    
    role: Mapped[Role] = relationship("Role", back_populates="users", lazy="selectin")

    def validate_invariants(self) -> None:
        """Validates core business rules for user entities."""
        if not self.email or "@" not in self.email:
            raise ValueError("A valid email address is required.")
        if not self.full_name:
            raise ValueError("Full name cannot be empty.")
        if not self.password_hash:
            raise ValueError("Password hash must be populated.")
