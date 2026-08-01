import uuid
from datetime import datetime, date
from typing import Optional, List, Dict
from pydantic import BaseModel, Field, ConfigDict


# =========================================================================
# REPORT TEMPLATE SCHEMAS
# =========================================================================

class TemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = Field(default=None, max_length=255)
    config_json: dict = Field(..., description="Query aggregations, filters, column fields configuration.")


class TemplateResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    name: str
    description: Optional[str]
    config_json: dict
    created_by_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# SAVED REPORT RUN SCHEMAS
# =========================================================================

class SavedReportCreate(BaseModel):
    template_uuid: uuid.UUID
    name: str = Field(..., min_length=1, max_length=150)
    query_parameters_json: Optional[dict] = Field(default=None)


class SavedReportResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    template_id: int
    name: str
    query_parameters_json: Optional[dict]
    created_by_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
