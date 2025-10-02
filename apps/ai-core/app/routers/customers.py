from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from ..models.erp_models import Customer, CustomerCreate, CustomerUpdate, CustomerStatus
from ..data.mock_data import mock_db

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("/", response_model=List[Customer])
async def get_customers(
    status: Optional[CustomerStatus] = None,
    search: Optional[str] = Query(None, description="Search by name or email"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get all customers with optional filtering"""
    customers = list(mock_db.customers.values())
    
    # Filter by status
    if status:
        customers = [c for c in customers if c.status == status]
    
    # Search filter
    if search:
        search_lower = search.lower()
        customers = [c for c in customers if 
                    search_lower in c.name.lower() or 
                    search_lower in c.email.lower()]
    
    # Sort by created_at desc
    customers.sort(key=lambda x: x.created_at or datetime.min, reverse=True)
    
    # Pagination
    return customers[offset:offset + limit]

@router.get("/{customer_id}", response_model=Customer)
async def get_customer(customer_id: int):
    """Get a specific customer by ID"""
    if customer_id not in mock_db.customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    return mock_db.customers[customer_id]

@router.post("/", response_model=Customer)
async def create_customer(customer_data: CustomerCreate):
    """Create a new customer"""
    # Check if email already exists
    existing_emails = [c.email for c in mock_db.customers.values()]
    if customer_data.email in existing_emails:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    customer = Customer(
        id=mock_db.next_customer_id,
        created_at=datetime.now(),
        updated_at=datetime.now(),
        **customer_data.dict()
    )
    
    mock_db.customers[mock_db.next_customer_id] = customer
    mock_db.next_customer_id += 1
    
    return customer

@router.put("/{customer_id}", response_model=Customer)
async def update_customer(customer_id: int, customer_data: CustomerUpdate):
    """Update an existing customer"""
    if customer_id not in mock_db.customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    customer = mock_db.customers[customer_id]
    
    # Check email uniqueness if email is being updated
    if customer_data.email and customer_data.email != customer.email:
        existing_emails = [c.email for c in mock_db.customers.values() if c.id != customer_id]
        if customer_data.email in existing_emails:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    # Update fields
    update_data = customer_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)
    
    customer.updated_at = datetime.now()
    return customer

@router.delete("/{customer_id}")
async def delete_customer(customer_id: int):
    """Delete a customer"""
    if customer_id not in mock_db.customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    del mock_db.customers[customer_id]
    return {"message": "Customer deleted successfully"}

@router.get("/{customer_id}/orders")
async def get_customer_orders(customer_id: int):
    """Get all orders for a specific customer"""
    if customer_id not in mock_db.customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    orders = [order for order in mock_db.sales_orders.values() 
              if order.customer_id == customer_id]
    
    orders.sort(key=lambda x: x.created_at or datetime.min, reverse=True)
    return orders

@router.get("/stats/summary")
async def get_customer_stats():
    """Get customer statistics"""
    customers = list(mock_db.customers.values())
    
    total_customers = len(customers)
    active_customers = len([c for c in customers if c.status == CustomerStatus.ACTIVE])
    prospects = len([c for c in customers if c.status == CustomerStatus.PROSPECT])
    inactive_customers = len([c for c in customers if c.status == CustomerStatus.INACTIVE])
    
    return {
        "total_customers": total_customers,
        "active_customers": active_customers,
        "prospects": prospects,
        "inactive_customers": inactive_customers,
        "conversion_rate": round((active_customers / max(total_customers, 1)) * 100, 2)
    }
