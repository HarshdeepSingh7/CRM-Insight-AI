import pytest
from httpx import AsyncClient

from app.core import security


def test_password_hashing() -> None:
    """Verifies password hashes are correctly signed and evaluated."""
    password = "SuperSecretPassword123!"
    hashed = security.get_password_hash(password)
    
    assert hashed != password
    assert security.verify_password(password, hashed) is True
    assert security.verify_password("wrong_password", hashed) is False


def test_token_signatures() -> None:
    """Verifies encoding and decoding claims in JWT signatures."""
    user_uuid = "e36e67e3-0d5b-4c00-bb65-680c441b8a5d"
    access_token = security.create_access_token(subject=user_uuid)
    payload = security.decode_token(access_token)
    
    assert payload.get("sub") == user_uuid
    assert payload.get("type") == "access"


@pytest.mark.asyncio
async def test_health_check_endpoint(client: AsyncClient) -> None:
    """Checks healthy feedback indicators from status endpoints."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "status" in data["data"]
