import pytest
import pytest_asyncio
from typing import AsyncGenerator
from unittest.mock import AsyncMock, MagicMock
from fastapi import FastAPI
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.core.database import get_db

# Create mock session
@pytest.fixture
def mock_db() -> MagicMock:
    db = MagicMock(spec=AsyncMock)
    db.execute = AsyncMock()
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    db.close = AsyncMock()
    return db


@pytest_asyncio.fixture
async def client(mock_db: MagicMock) -> AsyncGenerator[AsyncClient, None]:
    """Overrides get_db dependency to yield mock_db for endpoint calls."""
    app.dependency_overrides[get_db] = lambda: mock_db
    
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver"
    ) as ac:
        yield ac
        
    app.dependency_overrides.clear()
