import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import (
    IReportTemplateRepository,
    ISavedReportRepository,
    IForecastRepository,
    IKPIMetricRepository,
    IMLModelRepository
)
from app.domain.analytics.entities import ReportTemplate, SavedReport, ForecastModel, KPIMetric, MLModelMetadata


class SqlAlchemyReportTemplateRepository(IReportTemplateRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, template_uuid: uuid.UUID) -> Optional[ReportTemplate]:
        stmt = select(ReportTemplate).where(
            and_(
                ReportTemplate.tenant_id == tenant_id,
                ReportTemplate.uuid == template_uuid,
                ReportTemplate.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_templates(self, tenant_id: int) -> List[ReportTemplate]:
        stmt = select(ReportTemplate).where(
            and_(
                ReportTemplate.tenant_id == tenant_id,
                ReportTemplate.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, template: ReportTemplate) -> ReportTemplate:
        self.session.add(template)
        return template


class SqlAlchemySavedReportRepository(ISavedReportRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, report_uuid: uuid.UUID) -> Optional[SavedReport]:
        stmt = select(SavedReport).where(
            and_(
                SavedReport.tenant_id == tenant_id,
                SavedReport.uuid == report_uuid,
                SavedReport.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_saved(self, tenant_id: int) -> List[SavedReport]:
        stmt = select(SavedReport).where(
            and_(
                SavedReport.tenant_id == tenant_id,
                SavedReport.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, report: SavedReport) -> SavedReport:
        self.session.add(report)
        return report


class SqlAlchemyForecastRepository(IForecastRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_forecasts(self, tenant_id: int, skip: int = 0, limit: int = 100) -> List[ForecastModel]:
        stmt = select(ForecastModel).where(
            and_(
                ForecastModel.tenant_id == tenant_id,
                ForecastModel.deleted_at == None
            )
        ).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, forecast: ForecastModel) -> ForecastModel:
        self.session.add(forecast)
        return forecast


class SqlAlchemyKPIMetricRepository(IKPIMetricRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_metrics(self, tenant_id: int) -> List[KPIMetric]:
        stmt = select(KPIMetric).where(
            and_(
                KPIMetric.tenant_id == tenant_id,
                KPIMetric.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, metric: KPIMetric) -> KPIMetric:
        self.session.add(metric)
        return metric


class SqlAlchemyMLModelRepository(IMLModelRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_name(self, tenant_id: int, model_name: str) -> Optional[MLModelMetadata]:
        stmt = select(MLModelMetadata).where(
            and_(
                MLModelMetadata.tenant_id == tenant_id,
                MLModelMetadata.model_name == model_name,
                MLModelMetadata.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def add(self, model: MLModelMetadata) -> MLModelMetadata:
        self.session.add(model)
        return model
