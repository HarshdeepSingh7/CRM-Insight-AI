import uuid
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.core import security
from app.core.exceptions import ValidationError
from app.domain.security.entities import User


class CreateUserCommand(BaseModel):
    """Command payload to register a new user."""
    email: EmailStr = Field(..., description="User email address.")
    password: str = Field(..., min_length=8, description="Secure account password.")
    full_name: str = Field(..., min_length=1, max_length=100)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    role_id: int = Field(..., description="Target role ID assignment.")


class CreateUserCommandHandler:
    """Processes user registration logic within a transaction."""

    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow

    async def handle(self, command: CreateUserCommand) -> User:
        """Validates credentials, hashes passwords, and saves the new User."""
        async with self.uow:
            # Check for email duplicates
            existing_user = await self.uow.users.get_by_email(email=command.email)
            if existing_user:
                raise ValidationError(f"A user with email address '{command.email}' already exists.")
            
            # Check if role exists
            role = await self.uow.roles.get_by_id(id=command.role_id)
            if not role:
                raise ValidationError(f"Role ID '{command.role_id}' is invalid.")

            # Hash the plain password using bcrypt
            hashed_password = security.get_password_hash(command.password)

            # Instantiate User domain entity
            user = User(
                role_id=command.role_id,
                email=command.email,
                password_hash=hashed_password,
                full_name=command.full_name,
                phone_number=command.phone_number,
                status="active"
            )

            # Validate domain invariants
            user.validate_invariants()

            # Save via repository interface
            await self.uow.users.add(user)
            await self.uow.commit()

            return user
