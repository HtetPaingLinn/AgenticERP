from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Customer Models
class CustomerStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PROSPECT = "prospect"

class Customer(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    phone: str
    address: str
    city: str
    country: str
    status: CustomerStatus = CustomerStatus.ACTIVE
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: str
    address: str
    city: str
    country: str
    status: CustomerStatus = CustomerStatus.ACTIVE

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    status: Optional[CustomerStatus] = None

# Product Models
class ProductCategory(str, Enum):
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    FOOD = "food"
    BOOKS = "books"
    HOME = "home"
    SPORTS = "sports"
    OTHER = "other"

class Product(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    category: ProductCategory
    price: float = Field(..., gt=0)
    cost: float = Field(..., gt=0)
    sku: str
    barcode: Optional[str] = None
    supplier_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class ProductCreate(BaseModel):
    name: str
    description: str
    category: ProductCategory
    price: float = Field(..., gt=0)
    cost: float = Field(..., gt=0)
    sku: str
    barcode: Optional[str] = None
    supplier_id: Optional[int] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ProductCategory] = None
    price: Optional[float] = Field(None, gt=0)
    cost: Optional[float] = Field(None, gt=0)
    sku: Optional[str] = None
    barcode: Optional[str] = None
    supplier_id: Optional[int] = None

# Inventory Models
class InventoryItem(BaseModel):
    id: Optional[int] = None
    product_id: int
    quantity: int = Field(..., ge=0)
    reserved_quantity: int = Field(default=0, ge=0)
    reorder_level: int = Field(default=10, ge=0)
    warehouse_location: Optional[str] = None
    last_updated: Optional[datetime] = None

class InventoryUpdate(BaseModel):
    quantity: Optional[int] = Field(None, ge=0)
    reserved_quantity: Optional[int] = Field(None, ge=0)
    reorder_level: Optional[int] = Field(None, ge=0)
    warehouse_location: Optional[str] = None

# Sales Models
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., gt=0)
    total_price: float = Field(..., gt=0)

class SalesOrder(BaseModel):
    id: Optional[int] = None
    customer_id: int
    order_date: datetime
    status: OrderStatus = OrderStatus.PENDING
    items: List[OrderItem]
    subtotal: float = Field(..., gt=0)
    tax_amount: float = Field(default=0, ge=0)
    total_amount: float = Field(..., gt=0)
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class SalesOrderCreate(BaseModel):
    customer_id: int
    items: List[OrderItem]
    tax_rate: float = Field(default=0.1, ge=0, le=1)
    notes: Optional[str] = None

# Finance Models
class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class Transaction(BaseModel):
    id: Optional[int] = None
    type: TransactionType
    amount: float = Field(..., gt=0)
    description: str
    category: str
    date: datetime
    reference: Optional[str] = None
    created_at: Optional[datetime] = None

class TransactionCreate(BaseModel):
    type: TransactionType
    amount: float = Field(..., gt=0)
    description: str
    category: str
    date: Optional[datetime] = None
    reference: Optional[str] = None

# Employee Models
class EmployeeStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    TERMINATED = "terminated"

class Employee(BaseModel):
    id: Optional[int] = None
    employee_id: str
    first_name: str
    last_name: str
    email: str
    phone: str
    department: str
    position: str
    salary: float = Field(..., gt=0)
    hire_date: datetime
    status: EmployeeStatus = EmployeeStatus.ACTIVE
    manager_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class EmployeeCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    email: str
    phone: str
    department: str
    position: str
    salary: float = Field(..., gt=0)
    hire_date: datetime
    manager_id: Optional[int] = None

# Supplier Models
class Supplier(BaseModel):
    id: Optional[int] = None
    name: str
    contact_person: str
    email: str
    phone: str
    address: str
    city: str
    country: str
    created_at: Optional[datetime] = None

class SupplierCreate(BaseModel):
    name: str
    contact_person: str
    email: str
    phone: str
    address: str
    city: str
    country: str
