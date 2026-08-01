import uuid
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# =========================================================================
# PIPELINE & STAGE SCHEMAS
# =========================================================================

class StageResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    stage_name: str
    probability: float
    display_order: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class PipelineResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    name: str
    description: Optional[str]
    is_default: bool
    stages: List[StageResponse]

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# LEAD SCHEMAS
# =========================================================================

class LeadCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    company_name: Optional[str] = Field(default=None, max_length=150)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    lead_source_id: Optional[int] = Field(default=None)
    assigned_rep_id: Optional[int] = Field(default=None)


class LeadResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    first_name: str
    last_name: str
    email: EmailStr
    company_name: Optional[str]
    phone_number: Optional[str]
    lead_score: int
    status: str
    converted_customer_id: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# DEAL & OPPORTUNITY SCHEMAS
# =========================================================================

class DealCreate(BaseModel):
    customer_id: int
    assigned_rep_id: int
    stage_id: int
    pipeline_id: int
    title: str = Field(..., min_length=1, max_length=150)
    value: float = Field(default=0.00, ge=0)
    win_probability: float = Field(default=0.00, ge=0, le=100)
    expected_close_date: Optional[date] = Field(default=None)


class DealResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    assigned_rep_id: int
    stage_id: int
    pipeline_id: int
    title: str
    value: float
    win_probability: float
    expected_close_date: Optional[date]
    actual_close_date: Optional[date]
    lost_reason: Optional[str]
    won_reason: Optional[str]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# PRODUCT SCHEMAS
# =========================================================================

class ProductCreate(BaseModel):
    category_id: int
    sku: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = Field(default=None)
    unit_price: float = Field(..., ge=0)
    inventory_count: int = Field(default=0, ge=0)


class ProductResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    category_id: int
    sku: str
    name: str
    description: Optional[str]
    unit_price: float
    inventory_count: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================================================================
# ORDER, INVOICE & PAYMENT SCHEMAS
# =========================================================================

class OrderCreate(BaseModel):
    customer_id: int
    deal_id: Optional[int] = None
    total_amount: float = Field(..., ge=0)


class OrderResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    customer_id: int
    deal_id: Optional[int]
    total_amount: float
    order_date: datetime
    shipping_status: str
    fulfillment_date: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class InvoiceResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    order_id: int
    invoice_number: str
    amount_due: float
    tax_amount: float
    due_date: date
    issued_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)


class PaymentResponse(BaseModel):
    id: int
    uuid: uuid.UUID
    invoice_id: int
    amount_paid: float
    payment_method: str
    transaction_reference: Optional[str]
    payment_date: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)
