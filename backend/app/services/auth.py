from app.core.redis import get_redis


class AuthService:
    """Business logic dealing with system authentication gates."""

    async def authenticate(self, db, email: str, password: str):
        """Authenticate user credentials using Unit of Work."""
        from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
        from app.core import security
        from app.core.exceptions import AuthenticationError

        uow = SqlAlchemyUnitOfWork(db)
        user = await uow.users.get_by_email(email=email)
        if not user:
            raise AuthenticationError("Invalid email or password.")

        if not security.verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid email or password.")

        if user.status != "active":
            raise AuthenticationError("This user account is currently deactivated.")

        return user

    async def generate_tokens(self, user):
        """Issue access and refresh token pairs."""
        from app.core import security
        from app.schemas.auth import Token

        user_uuid_str = str(user.uuid)
        access_token = security.create_access_token(subject=user_uuid_str)
        refresh_token = security.create_refresh_token(subject=user_uuid_str)

        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )

    async def revoke_refresh_token(self, token_subject: str, expiry_seconds: int) -> None:
        """Blacklist a refresh token in Redis upon logout."""
        client = get_redis()
        await client.setex(
            name=f"blacklist:refresh:{token_subject}",
            time=expiry_seconds,
            value="revoked"
        )

    async def is_refresh_token_revoked(self, token_subject: str) -> bool:
        """Check if a refresh token has been blacklisted."""
        client = get_redis()
        status = await client.get(f"blacklist:refresh:{token_subject}")
        return status == "revoked"


auth_service = AuthService()
