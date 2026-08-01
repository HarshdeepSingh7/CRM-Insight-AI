import uuid as uuid_pkg
from datetime import datetime
from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator, BINARY


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    Uses MySQL's BINARY(16) to store UUID data.
    """
    impl = BINARY
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(BINARY(16))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid_pkg.UUID):
            return value.bytes
        try:
            return uuid_pkg.UUID(value).bytes
        except ValueError:
            return value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        return uuid_pkg.UUID(bytes=value)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database models."""
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(GUID, unique=True, nullable=False, default=uuid_pkg.uuid4)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")

    
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )
    deleted_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=True, default=None
    )
