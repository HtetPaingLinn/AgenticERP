from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

# Simple models without complex imports
class SimpleCustomer(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    address: str
    city: str
    country: str
    status: str = "active"
    created_at: Optional[datetime] = None

class SimpleCustomerCreate(BaseModel):
    name: str
    email: str
    phone: str
    address: str
    city: str
    country: str
    status: str = "active"

# Simple in-memory data store
simple_customers = {
    1: SimpleCustomer(
        id=1, name="Acme Corporation", email="contact@acme.com", 
        phone="+1-555-0101", address="123 Business St", city="New York", 
        country="USA", status="active", created_at=datetime.now()
    ),
    2: SimpleCustomer(
        id=2, name="Tech Solutions Inc", email="info@techsolutions.com", 
        phone="+1-555-0102", address="456 Tech Ave", city="San Francisco", 
        country="USA", status="active", created_at=datetime.now()
    ),
    3: SimpleCustomer(
        id=3, name="Global Enterprises", email="sales@global.com", 
        phone="+1-555-0103", address="789 Global Blvd", city="Chicago", 
        country="USA", status="prospect", created_at=datetime.now()
    )
}

next_customer_id = 4

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("/", response_model=List[SimpleCustomer])
async def get_customers():
    """Get all customers"""
    return list(simple_customers.values())

@router.get("/{customer_id}", response_model=SimpleCustomer)
async def get_customer(customer_id: int):
    """Get a specific customer by ID"""
    if customer_id not in simple_customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    return simple_customers[customer_id]

@router.post("/", response_model=SimpleCustomer)
async def create_customer(customer_data: SimpleCustomerCreate):
    """Create a new customer"""
    global next_customer_id
    
    # Check if email already exists
    existing_emails = [c.email for c in simple_customers.values()]
    if customer_data.email in existing_emails:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    customer = SimpleCustomer(
        id=next_customer_id,
        created_at=datetime.now(),
        **customer_data.dict()
    )
    
    simple_customers[next_customer_id] = customer
    next_customer_id += 1
    
    return customer

@router.get("/stats/summary")
async def get_customer_stats():
    """Get customer statistics"""
    customers = list(simple_customers.values())
    
    total_customers = len(customers)
    active_customers = len([c for c in customers if c.status == "active"])
    prospects = len([c for c in customers if c.status == "prospect"])
    
    return {
        "total_customers": total_customers,
        "active_customers": active_customers,
        "prospects": prospects,
        "inactive_customers": total_customers - active_customers - prospects
    }
