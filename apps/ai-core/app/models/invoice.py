from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Enum
from sqlalchemy.types import DECIMAL as Decimal
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum

class InvoiceStatus(enum.Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class Invoice(BaseModel):
    __tablename__ = "invoices"
    
    invoice_number = Column(String(50), unique=True, index=True, nullable=False)
    customer_name = Column(String(100), nullable=False)
    customer_email = Column(String(100), nullable=False)
    amount = Column(Decimal(10, 2), nullable=False)
    tax_amount = Column(Decimal(10, 2), default=0)
    total_amount = Column(Decimal(10, 2), nullable=False)
    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.DRAFT)
    due_date = Column(DateTime(timezone=True), nullable=False)
    description = Column(String(500))
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationship
    creator = relationship("User", backref="invoices")
