from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
from ..models.erp_models import SalesOrder, SalesOrderCreate, OrderStatus, OrderItem
from ..data.mock_data import mock_db

router = APIRouter(prefix="/sales", tags=["Sales"])

@router.get("/orders", response_model=List[SalesOrder])
async def get_sales_orders(
    status: Optional[OrderStatus] = None,
    customer_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get all sales orders with optional filtering"""
    orders = list(mock_db.sales_orders.values())
    
    # Filter by status
    if status:
        orders = [o for o in orders if o.status == status]
    
    # Filter by customer
    if customer_id:
        orders = [o for o in orders if o.customer_id == customer_id]
    
    # Date filters
    if start_date:
        orders = [o for o in orders if o.order_date >= start_date]
    if end_date:
        orders = [o for o in orders if o.order_date <= end_date]
    
    # Sort by order_date desc
    orders.sort(key=lambda x: x.order_date, reverse=True)
    
    # Pagination
    return orders[offset:offset + limit]

@router.get("/orders/{order_id}", response_model=SalesOrder)
async def get_sales_order(order_id: int):
    """Get a specific sales order by ID"""
    if order_id not in mock_db.sales_orders:
        raise HTTPException(status_code=404, detail="Sales order not found")
    return mock_db.sales_orders[order_id]

@router.post("/orders", response_model=SalesOrder)
async def create_sales_order(order_data: SalesOrderCreate):
    """Create a new sales order"""
    # Validate customer exists
    if order_data.customer_id not in mock_db.customers:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    # Validate products exist and calculate totals
    subtotal = 0
    validated_items = []
    
    for item in order_data.items:
        if item.product_id not in mock_db.products:
            raise HTTPException(status_code=400, detail=f"Product {item.product_id} not found")
        
        product = mock_db.products[item.product_id]
        
        # Check inventory availability
        inventory_item = next((inv for inv in mock_db.inventory.values() 
                              if inv.product_id == item.product_id), None)
        
        if inventory_item and inventory_item.quantity < item.quantity:
            raise HTTPException(
                status_code=400, 
                detail=f"Insufficient inventory for product {product.name}. Available: {inventory_item.quantity}, Requested: {item.quantity}"
            )
        
        # Use current product price if not specified
        unit_price = item.unit_price if item.unit_price else product.price
        total_price = item.quantity * unit_price
        
        validated_items.append(OrderItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=unit_price,
            total_price=total_price
        ))
        
        subtotal += total_price
    
    # Calculate tax and total
    tax_amount = subtotal * order_data.tax_rate
    total_amount = subtotal + tax_amount
    
    # Create order
    order = SalesOrder(
        id=mock_db.next_order_id,
        customer_id=order_data.customer_id,
        order_date=datetime.now(),
        status=OrderStatus.PENDING,
        items=validated_items,
        subtotal=round(subtotal, 2),
        tax_amount=round(tax_amount, 2),
        total_amount=round(total_amount, 2),
        notes=order_data.notes,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    mock_db.sales_orders[mock_db.next_order_id] = order
    
    # Reserve inventory
    for item in validated_items:
        inventory_item = next((inv for inv in mock_db.inventory.values() 
                              if inv.product_id == item.product_id), None)
        if inventory_item:
            inventory_item.reserved_quantity += item.quantity
            inventory_item.last_updated = datetime.now()
    
    mock_db.next_order_id += 1
    return order

@router.put("/orders/{order_id}/status")
async def update_order_status(order_id: int, status: OrderStatus):
    """Update the status of a sales order"""
    if order_id not in mock_db.sales_orders:
        raise HTTPException(status_code=404, detail="Sales order not found")
    
    order = mock_db.sales_orders[order_id]
    old_status = order.status
    order.status = status
    order.updated_at = datetime.now()
    
    # Handle inventory changes based on status
    if old_status == OrderStatus.PENDING and status == OrderStatus.CONFIRMED:
        # Move from reserved to confirmed (no inventory change needed)
        pass
    elif old_status in [OrderStatus.PENDING, OrderStatus.CONFIRMED] and status == OrderStatus.SHIPPED:
        # Reduce actual inventory when shipped
        for item in order.items:
            inventory_item = next((inv for inv in mock_db.inventory.values() 
                                  if inv.product_id == item.product_id), None)
            if inventory_item:
                inventory_item.quantity -= item.quantity
                inventory_item.reserved_quantity -= item.quantity
                inventory_item.last_updated = datetime.now()
    elif status == OrderStatus.CANCELLED:
        # Release reserved inventory
        for item in order.items:
            inventory_item = next((inv for inv in mock_db.inventory.values() 
                                  if inv.product_id == item.product_id), None)
            if inventory_item:
                inventory_item.reserved_quantity -= item.quantity
                inventory_item.last_updated = datetime.now()
    
    return {"message": f"Order status updated to {status.value}", "order": order}

@router.delete("/orders/{order_id}")
async def delete_sales_order(order_id: int):
    """Delete a sales order (only if pending or cancelled)"""
    if order_id not in mock_db.sales_orders:
        raise HTTPException(status_code=404, detail="Sales order not found")
    
    order = mock_db.sales_orders[order_id]
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.CANCELLED]:
        raise HTTPException(
            status_code=400, 
            detail="Can only delete pending or cancelled orders"
        )
    
    # Release reserved inventory if pending
    if order.status == OrderStatus.PENDING:
        for item in order.items:
            inventory_item = next((inv for inv in mock_db.inventory.values() 
                                  if inv.product_id == item.product_id), None)
            if inventory_item:
                inventory_item.reserved_quantity -= item.quantity
                inventory_item.last_updated = datetime.now()
    
    del mock_db.sales_orders[order_id]
    return {"message": "Sales order deleted successfully"}

@router.get("/stats/summary")
async def get_sales_stats():
    """Get sales statistics"""
    orders = list(mock_db.sales_orders.values())
    
    # Current month stats
    current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    current_month_orders = [o for o in orders if o.order_date >= current_month_start]
    
    # Previous month stats
    prev_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
    prev_month_orders = [o for o in orders if prev_month_start <= o.order_date < current_month_start]
    
    total_orders = len(orders)
    total_revenue = sum(o.total_amount for o in orders)
    current_month_revenue = sum(o.total_amount for o in current_month_orders)
    prev_month_revenue = sum(o.total_amount for o in prev_month_orders)
    
    # Status breakdown
    status_breakdown = {}
    for status in OrderStatus:
        status_breakdown[status.value] = len([o for o in orders if o.status == status])
    
    # Growth calculation
    revenue_growth = 0
    if prev_month_revenue > 0:
        revenue_growth = ((current_month_revenue - prev_month_revenue) / prev_month_revenue) * 100
    
    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "current_month_revenue": round(current_month_revenue, 2),
        "previous_month_revenue": round(prev_month_revenue, 2),
        "revenue_growth_percentage": round(revenue_growth, 2),
        "status_breakdown": status_breakdown,
        "average_order_value": round(total_revenue / max(total_orders, 1), 2)
    }

@router.get("/reports/top-products")
async def get_top_selling_products(limit: int = Query(10, ge=1, le=50)):
    """Get top selling products by quantity"""
    product_sales = {}
    
    for order in mock_db.sales_orders.values():
        if order.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
            for item in order.items:
                if item.product_id not in product_sales:
                    product_sales[item.product_id] = {
                        "product_id": item.product_id,
                        "product_name": mock_db.products.get(item.product_id, Product(name="Unknown")).name,
                        "total_quantity": 0,
                        "total_revenue": 0
                    }
                product_sales[item.product_id]["total_quantity"] += item.quantity
                product_sales[item.product_id]["total_revenue"] += item.total_price
    
    # Sort by total quantity
    top_products = sorted(product_sales.values(), 
                         key=lambda x: x["total_quantity"], 
                         reverse=True)[:limit]
    
    return top_products
