from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from ..models.erp_models import Product, ProductCreate, ProductUpdate, ProductCategory, InventoryItem, InventoryUpdate
from ..data.mock_data import mock_db

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/", response_model=List[Product])
async def get_products(
    category: Optional[ProductCategory] = None,
    search: Optional[str] = Query(None, description="Search by name, description, or SKU"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """Get all products with optional filtering"""
    products = list(mock_db.products.values())
    
    # Filter by category
    if category:
        products = [p for p in products if p.category == category]
    
    # Search filter
    if search:
        search_lower = search.lower()
        products = [p for p in products if 
                   search_lower in p.name.lower() or 
                   search_lower in p.description.lower() or
                   search_lower in p.sku.lower()]
    
    # Price filters
    if min_price is not None:
        products = [p for p in products if p.price >= min_price]
    if max_price is not None:
        products = [p for p in products if p.price <= max_price]
    
    # Sort by created_at desc
    products.sort(key=lambda x: x.created_at or datetime.min, reverse=True)
    
    # Pagination
    return products[offset:offset + limit]

@router.get("/{product_id}", response_model=Product)
async def get_product(product_id: int):
    """Get a specific product by ID"""
    if product_id not in mock_db.products:
        raise HTTPException(status_code=404, detail="Product not found")
    return mock_db.products[product_id]

@router.post("/", response_model=Product)
async def create_product(product_data: ProductCreate):
    """Create a new product"""
    # Check if SKU already exists
    existing_skus = [p.sku for p in mock_db.products.values()]
    if product_data.sku in existing_skus:
        raise HTTPException(status_code=400, detail="SKU already exists")
    
    product = Product(
        id=mock_db.next_product_id,
        created_at=datetime.now(),
        updated_at=datetime.now(),
        **product_data.dict()
    )
    
    mock_db.products[mock_db.next_product_id] = product
    
    # Create corresponding inventory item
    inventory_item = InventoryItem(
        id=mock_db.next_inventory_id,
        product_id=mock_db.next_product_id,
        quantity=0,
        reserved_quantity=0,
        reorder_level=10,
        warehouse_location="A1-1",
        last_updated=datetime.now()
    )
    mock_db.inventory[mock_db.next_inventory_id] = inventory_item
    
    mock_db.next_product_id += 1
    mock_db.next_inventory_id += 1
    
    return product

@router.put("/{product_id}", response_model=Product)
async def update_product(product_id: int, product_data: ProductUpdate):
    """Update an existing product"""
    if product_id not in mock_db.products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product = mock_db.products[product_id]
    
    # Check SKU uniqueness if SKU is being updated
    if product_data.sku and product_data.sku != product.sku:
        existing_skus = [p.sku for p in mock_db.products.values() if p.id != product_id]
        if product_data.sku in existing_skus:
            raise HTTPException(status_code=400, detail="SKU already exists")
    
    # Update fields
    update_data = product_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    product.updated_at = datetime.now()
    return product

@router.delete("/{product_id}")
async def delete_product(product_id: int):
    """Delete a product"""
    if product_id not in mock_db.products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Also delete corresponding inventory item
    inventory_items_to_delete = [inv_id for inv_id, inv in mock_db.inventory.items() 
                                if inv.product_id == product_id]
    for inv_id in inventory_items_to_delete:
        del mock_db.inventory[inv_id]
    
    del mock_db.products[product_id]
    return {"message": "Product deleted successfully"}

@router.get("/{product_id}/inventory", response_model=InventoryItem)
async def get_product_inventory(product_id: int):
    """Get inventory information for a specific product"""
    if product_id not in mock_db.products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    inventory_item = next((inv for inv in mock_db.inventory.values() 
                          if inv.product_id == product_id), None)
    
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    
    return inventory_item

@router.put("/{product_id}/inventory", response_model=InventoryItem)
async def update_product_inventory(product_id: int, inventory_data: InventoryUpdate):
    """Update inventory for a specific product"""
    if product_id not in mock_db.products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    inventory_item = next((inv for inv in mock_db.inventory.values() 
                          if inv.product_id == product_id), None)
    
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    
    # Update fields
    update_data = inventory_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(inventory_item, field, value)
    
    inventory_item.last_updated = datetime.now()
    return inventory_item

@router.get("/categories/list")
async def get_product_categories():
    """Get list of all product categories"""
    return [{"value": cat.value, "label": cat.value.title()} for cat in ProductCategory]

@router.get("/stats/summary")
async def get_product_stats():
    """Get product statistics"""
    products = list(mock_db.products.values())
    inventory_items = list(mock_db.inventory.values())
    
    total_products = len(products)
    total_inventory_value = sum(
        (mock_db.products.get(inv.product_id, Product(price=0, cost=0)).cost * inv.quantity)
        for inv in inventory_items
    )
    
    low_stock_items = len([inv for inv in inventory_items 
                          if inv.quantity <= inv.reorder_level])
    
    out_of_stock_items = len([inv for inv in inventory_items 
                             if inv.quantity == 0])
    
    category_breakdown = {}
    for product in products:
        category = product.category.value
        if category not in category_breakdown:
            category_breakdown[category] = 0
        category_breakdown[category] += 1
    
    return {
        "total_products": total_products,
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_items": low_stock_items,
        "out_of_stock_items": out_of_stock_items,
        "category_breakdown": category_breakdown
    }
