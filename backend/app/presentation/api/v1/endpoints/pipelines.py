import uuid
from typing import List, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas.base import ApiResponse
from app.schemas.sales import PipelineResponse

router = APIRouter()


@router.get("", response_model=ApiResponse[List[PipelineResponse]])
async def list_pipelines(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[PipelineResponse]]:
    """List all configured pipelines and stages for the tenant context."""
    uow = SqlAlchemyUnitOfWork(db)
    pipelines = await uow.pipelines.list_all(tenant_id=tenant_id)
    
    return ApiResponse(
        success=True,
        data=[PipelineResponse.model_validate(p) for p in pipelines],
        message="Fetched sales pipelines."
    )
