import uuid
from datetime import datetime, date
from typing import List, Optional
from sqlalchemy import String, ForeignKey, BigInteger, Column, Table, DateTime, Date, DECIMAL, Boolean, JSON, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Pipeline(Base):
    """Domain Entity representing a sales pipeline containing custom stages."""
    __tablename__ = "pipelines"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    permissions_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # Pipeline role restrictions

    stages: Mapped[List["DealStage"]] = relationship("DealStage", back_populates="pipeline", order_by="DealStage.display_order")


class DealStage(Base):
    """Domain Entity representing a customizable opportunity stage."""
    __tablename__ = "deal_stages"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    pipeline_id: Mapped[int] = mapped_column(ForeignKey("pipelines.id", ondelete="CASCADE"), nullable=False)
    stage_name: Mapped[str] = mapped_column(String(100), nullable=False)
    probability: Mapped[float] = mapped_column(DECIMAL(5, 2), nullable=False, default=0.00) # Stage success probability
    display_order: Mapped[int] = mapped_column(Integer, default=0)

    pipeline: Mapped["Pipeline"] = relationship("Pipeline", back_populates="stages")
    deals: Mapped[List["Deal"]] = relationship("Deal", back_populates="stage")


class Deal(Base):
    """Domain Entity representing sales opportunities."""
    __tablename__ = "deals"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    assigned_rep_id: Mapped[int] = mapped_column(Integer, nullable=False)
    stage_id: Mapped[int] = mapped_column(ForeignKey("deal_stages.id", ondelete="RESTRICT"), nullable=False)
    pipeline_id: Mapped[int] = mapped_column(ForeignKey("pipelines.id", ondelete="RESTRICT"), nullable=False)

    title: Mapped[str] = mapped_column(String(150), nullable=False)
    value: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)
    win_probability: Mapped[float] = mapped_column(DECIMAL(5, 2), default=0.00)
    
    expected_close_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    actual_close_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    lost_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    won_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    stage: Mapped["DealStage"] = relationship("DealStage", back_populates="deals")
    orders: Mapped[List["Order"]] = relationship("Order", back_populates="deal")

    def validate_invariants(self) -> None:
        if self.value < 0:
            raise ValueError("Deal value cannot be negative.")
        if not (0 <= self.win_probability <= 100):
            raise ValueError("Win probability must range between 0 and 100.")


class Lead(Base):
    """Domain Entity representing marketing leads."""
    __tablename__ = "leads"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    lead_source_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    assigned_rep_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    converted_customer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    lead_score: Mapped[int] = mapped_column(Integer, default=0)


class Product(Base):
    """Domain Entity representing inventory items."""
    __tablename__ = "products"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    category_id: Mapped[int] = mapped_column(Integer, nullable=False)
    sku: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unit_price: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)
    inventory_count: Mapped[int] = mapped_column(Integer, default=0)

    def validate_invariants(self) -> None:
        if self.unit_price < 0:
            raise ValueError("Product unit price must be positive.")
        if self.inventory_count < 0:
            raise ValueError("Inventory count cannot fall below zero.")


class Order(Base):
    """Domain Entity representing customer purchase orders."""
    __tablename__ = "orders"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    deal_id: Mapped[Optional[int]] = mapped_column(ForeignKey("deals.id", ondelete="SET NULL"), nullable=True)
    
    total_amount: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)
    order_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    shipping_status: Mapped[str] = mapped_column(String(50), default="pending") # pending, shipped, delivered
    fulfillment_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    deal: Mapped[Optional[Deal]] = relationship("Deal", back_populates="orders")
    items: Mapped[List["OrderItem"]] = relationship("OrderItem", back_populates="order")
    invoice: Mapped[Optional["Invoice"]] = relationship("Invoice", back_populates="order")


class OrderItem(Base):
    """Domain Entity representing order product item details."""
    __tablename__ = "order_items"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), primary_key=True)
    
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    unit_price: Mapped[float] = mapped_column(DECIMAL(15, 2), nullable=False)
    discount: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)

    order: Mapped["Order"] = relationship("Order", back_populates="items")


class Invoice(Base):
    """Domain Entity representing customer invoices."""
    __tablename__ = "invoices"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="RESTRICT"), unique=True, nullable=False)
    invoice_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    amount_due: Mapped[float] = mapped_column(DECIMAL(15, 2), nullable=False)
    tax_amount: Mapped[float] = mapped_column(DECIMAL(15, 2), default=0.00)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    issued_date: Mapped[date] = mapped_column(Date, nullable=False)

    order: Mapped["Order"] = relationship("Order", back_populates="invoice")
    payments: Mapped[List["Payment"]] = relationship("Payment", back_populates="invoice")


class Payment(Base):
    """Domain Entity representing transaction payments."""
    __tablename__ = "payments"

    tenant_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id", ondelete="RESTRICT"), nullable=False)
    
    amount_paid: Mapped[float] = mapped_column(DECIMAL(15, 2), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(50), nullable=False)
    transaction_reference: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    payment_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    invoice: Mapped["Invoice"] = relationship("Invoice", back_populates="payments")
