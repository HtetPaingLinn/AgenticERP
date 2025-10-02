#!/usr/bin/env python3
"""Test script to check ERP router imports"""

import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

print("Testing ERP router imports...")

try:
    print("1. Testing models import...")
    from app.models.erp_models import Customer, Product
    print("✅ Models imported successfully")
    
    print("2. Testing mock data import...")
    from app.data.mock_data import mock_db
    print("✅ Mock data imported successfully")
    print(f"   - Customers: {len(mock_db.customers)}")
    print(f"   - Products: {len(mock_db.products)}")
    
    print("3. Testing customers router import...")
    from app.routers.customers import router as customers_router
    print("✅ Customers router imported successfully")
    print(f"   - Router prefix: {customers_router.prefix}")
    
    print("4. Testing products router import...")
    from app.routers.products import router as products_router
    print("✅ Products router imported successfully")
    print(f"   - Router prefix: {products_router.prefix}")
    
    print("5. Testing sales router import...")
    from app.routers.sales import router as sales_router
    print("✅ Sales router imported successfully")
    print(f"   - Router prefix: {sales_router.prefix}")
    
    print("\n🎉 All ERP routers imported successfully!")
    
except Exception as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
