import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Customer(Base):
    """Domain Entity representing a Customer profile."""
    __tablename__ = "customers"

    
    tenant_id: Mapped[int] = mapped_column(nullable=False, index=True) # Logical tenant isolation boundary
    company_id: Mapped[Optional[int]] = mapped_column(nullable=True)
    assigned_rep_id: Mapped[Optional[int]] = mapped_column(nullable=True)
    
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    def validate_invariants(self) -> None:
        """Enforces domain rules on Customer profiles."""
        if not self.first_name or not self.last_name:
            raise ValueError("Customer name fields cannot be empty.")
        if "@" not in self.email:
            raise ValueError("Invalid email format.")
        if not self.tenant_id:
            raise ValueError("Customer must be assigned to a valid tenant boundary.")
