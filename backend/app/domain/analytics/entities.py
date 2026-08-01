import uuid
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy import String, ForeignKey, BigInteger, Column, Table, DateTime, Date, DECIMAL, Boolean, JSON, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ReportTemplate(Base):
    """Domain Entity representing custom report templates."""
    __tablename__ = "report_templates"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Configuration options for reports query structures
    config_json: Mapped[dict] = mapped_column(JSON, nullable=False) # Filters, aggregations, columns
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)


class SavedReport(Base):
    """Domain Entity representing compiled/saved report runs."""
    __tablename__ = "saved_reports"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("report_templates.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    
    query_parameters_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # Overridden filters
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)


class ForecastModel(Base):
    """Domain Entity representing forecasting outcomes and confidence weights."""
    __tablename__ = "forecasts"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    target_metric: Mapped[str] = mapped_column(String(100), nullable=False) # Revenue, ARR, LeadGrowth
    
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_value: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)
    confidence_score: Mapped[float] = mapped_column(DECIMAL(5, 2), default=0.00) # Range 0 to 100
    
    # Explainable AI feature maps (SHAP values)
    explanation_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # SHAP values output
    model_version: Mapped[str] = mapped_column(String(50), default="v1.0")

    def validate_invariants(self) -> None:
        if not (0 <= self.confidence_score <= 100):
            raise ValueError("Confidence score must range between 0 and 100.")


class KPIMetric(Base):
    """Domain Entity representing business health index metrics (MRR, ARR, CAC, CSAT)."""
    __tablename__ = "kpi_metrics"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    metric_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True) # ARR, CAC, LTV
    metric_value: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)
    recorded_date: Mapped[date] = mapped_column(Date, default=date.today, index=True)


class MLModelMetadata(Base):
    """Domain Entity representing machine learning feature parameters and scoring."""
    __tablename__ = "ml_models"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    model_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True) # ChurnPrediction, LeadScoring
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="inactive") # active, inactive, testing
    
    # Training scores & feature priorities
    metrics_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # accuracy, AUC
    feature_importance_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # Feature importance map
