from typing import Any
from sqlalchemy import and_, or_
from app.domain.customer.entities import Customer


class BaseSpecification:
    """Base Specification pattern interface."""
    
    def is_satisfied_by(self, candidate: Any) -> bool:
        raise NotImplementedError()

    def to_expression(self) -> Any:
        raise NotImplementedError()


class ActiveCustomerSpecification(BaseSpecification):
    """Filters only active customers."""

    def is_satisfied_by(self, customer: Customer) -> bool:
        return customer.status == "active" and customer.deleted_at is None

    def to_expression(self) -> Any:
        return and_(Customer.status == "active", Customer.deleted_at == None)


class CustomerByNameSpecification(BaseSpecification):
    """Filters customers matching a specific name pattern."""

    def __init__(self, name_query: str) -> None:
        self.name_query = name_query

    def is_satisfied_by(self, customer: Customer) -> bool:
        match = self.name_query.lower()
        return (
            match in customer.first_name.lower() or 
            match in customer.last_name.lower() or 
            match in customer.email.lower()
        )

    def to_expression(self) -> Any:
        pattern = f"%{self.name_query}%"
        return or_(
            Customer.first_name.ilike(pattern),
            Customer.last_name.ilike(pattern),
            Customer.email.ilike(pattern)
        )
