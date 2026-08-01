import uuid
from typing import List, Any
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.analytics import TemplateCreate, TemplateResponse
from app.application.analytics.queries import (
    GetKPISummaryQuery,
    GetKPISummaryQueryHandler,
    KPISummaryResponse,
    GenerateForecastQuery,
    GenerateForecastQueryHandler,
    ForecastResultResponse
)
from app.domain.analytics.entities import ReportTemplate

router = APIRouter()


@router.get("/kpis", response_model=ApiResponse[KPISummaryResponse])
async def get_kpi_dashboard_metrics(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[KPISummaryResponse]:
    """Retrieve summarized operational KPI metrics (ARR, CSAT, Win Rate, Revenue) for dashboard rendering."""
    uow = SqlAlchemyUnitOfWork(db)
    query = GetKPISummaryQuery(tenant_id=tenant_id)
    handler = GetKPISummaryQueryHandler(uow)
    metrics = await handler.handle(query)

    return ApiResponse(
        success=True,
        data=metrics,
        message="Fetched corporate KPI metrics."
    )


@router.get("/forecast", response_model=ApiResponse[ForecastResultResponse])
async def generate_predictive_sales_forecast(
    target_metric: str = Query(default="Revenue"),
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[ForecastResultResponse]:
    """Execute machine-learning ready forecasting algorithm model runs, returns confidence scores and SHAP explainability."""
    uow = SqlAlchemyUnitOfWork(db)
    query = GenerateForecastQuery(tenant_id=tenant_id, target_metric=target_metric)
    handler = GenerateForecastQueryHandler(uow)
    forecast = await handler.handle(query)

    return ApiResponse(
        success=True,
        data=forecast,
        message="Executed predictive forecast simulation."
    )


@router.post("/templates", response_model=ApiResponse[TemplateResponse], status_code=status.HTTP_201_CREATED)
async def create_custom_report_template(
    payload: TemplateCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[TemplateResponse]:
    """Register custom dynamic report template structures in the BI suite."""
    uow = SqlAlchemyUnitOfWork(db)
    async with uow:
        template = ReportTemplate(
            tenant_id=tenant_id,
            name=payload.name,
            description=payload.description,
            config_json=payload.config_json,
            created_by_id=current_user.id
        )
        await uow.report_templates.add(template)
        await uow.commit()

    return ApiResponse(
        success=True,
        data=TemplateResponse.model_validate(template),
        message="Registered custom report template."
    )


@router.get("/templates", response_model=ApiResponse[List[TemplateResponse]])
async def list_report_templates(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[TemplateResponse]]:
    """List custom report configurations for reporting builders."""
    uow = SqlAlchemyUnitOfWork(db)
    templates = await uow.report_templates.list_templates(tenant_id=tenant_id)

    return ApiResponse(
        success=True,
        data=[TemplateResponse.model_validate(t) for t in templates],
        message="Fetched custom report templates."
    )
