#!/usr/bin/env python3
"""
Test script to verify database connections and create sample data
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.db import test_connections, create_tables, get_db, get_mongo_db
from app.models import User, Invoice, InventoryItem
from app.models.user import UserRole
from app.models.invoice import InvoiceStatus
from app.schemas.mongo_schemas import ConversationSession, AgentAuditTrail, ConversationMessage, AgentAction
from datetime import datetime, timedelta
from decimal import Decimal

def test_postgres():
    """Test PostgreSQL connection and create sample data"""
    print("\n🔍 Testing PostgreSQL...")
    
    try:
        # Create tables
        create_tables()
        print("✅ Tables created successfully")
        
        # Get database session
        db = next(get_db())
        
        # Create sample user
        user = User(
            username="admin",
            email="admin@example.com",
            full_name="System Administrator",
            role=UserRole.ADMIN,
            hashed_password="hashed_password_here"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✅ Created user: {user.username} (ID: {user.id})")
        
        # Create sample inventory item
        item = InventoryItem(
            sku="LAPTOP001",
            name="Business Laptop",
            description="High-performance laptop for business use",
            category="Electronics",
            unit_price=Decimal("999.99"),
            quantity_in_stock=50,
            reorder_level=10,
            supplier="Tech Supplier Inc",
            location="Warehouse A"
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        print(f"✅ Created inventory item: {item.name} (SKU: {item.sku})")
        
        # Create sample invoice
        invoice = Invoice(
            invoice_number="INV-2024-001",
            customer_name="Acme Corp",
            customer_email="billing@acme.com",
            amount=Decimal("1999.98"),
            tax_amount=Decimal("200.00"),
            total_amount=Decimal("2199.98"),
            status=InvoiceStatus.SENT,
            due_date=datetime.now() + timedelta(days=30),
            description="2x Business Laptops",
            created_by=user.id
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        print(f"✅ Created invoice: {invoice.invoice_number} (Total: ${invoice.total_amount})")
        
        # Query data
        user_count = db.query(User).count()
        invoice_count = db.query(Invoice).count()
        item_count = db.query(InventoryItem).count()
        
        print(f"📊 Database summary: {user_count} users, {invoice_count} invoices, {item_count} items")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ PostgreSQL test failed: {e}")
        return False

def test_mongodb():
    """Test MongoDB connection and create sample data"""
    print("\n🔍 Testing MongoDB...")
    
    try:
        mongo_db = get_mongo_db()
        
        # Test conversation session
        session_data = {
            "user_id": 1,
            "session_id": "test_session_001",
            "messages": [
                {
                    "role": "user",
                    "content": "What's our revenue this quarter?",
                    "timestamp": datetime.utcnow(),
                    "metadata": {"source": "web"}
                },
                {
                    "role": "assistant", 
                    "content": "Based on the latest data, your revenue this quarter is $120,000.",
                    "timestamp": datetime.utcnow(),
                    "metadata": {"confidence": 0.95}
                }
            ],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "is_active": True
        }
        
        result = mongo_db.conversation_sessions.insert_one(session_data)
        print(f"✅ Created conversation session: {result.inserted_id}")
        
        # Test agent audit trail
        audit_data = {
            "session_id": "test_session_001",
            "user_id": 1,
            "agent_name": "LeadAgent",
            "actions": [
                {
                    "action_type": "query",
                    "action_data": {"query": "revenue this quarter", "table": "invoices"},
                    "timestamp": datetime.utcnow(),
                    "execution_time_ms": 150,
                    "success": True
                },
                {
                    "action_type": "response",
                    "action_data": {"response": "Revenue this quarter is $120,000"},
                    "timestamp": datetime.utcnow(),
                    "execution_time_ms": 50,
                    "success": True
                }
            ],
            "created_at": datetime.utcnow()
        }
        
        result = mongo_db.agent_audit_trail.insert_one(audit_data)
        print(f"✅ Created audit trail: {result.inserted_id}")
        
        # Query collections
        session_count = mongo_db.conversation_sessions.count_documents({})
        audit_count = mongo_db.agent_audit_trail.count_documents({})
        
        print(f"📊 MongoDB summary: {session_count} sessions, {audit_count} audit trails")
        
        return True
        
    except Exception as e:
        print(f"❌ MongoDB test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Testing Agentic ERP Database Setup")
    print("=" * 50)
    
    # Test basic connections
    if not test_connections():
        print("❌ Basic connection test failed. Make sure Docker containers are running.")
        return False
    
    # Test PostgreSQL
    postgres_ok = test_postgres()
    
    # Test MongoDB  
    mongo_ok = test_mongodb()
    
    print("\n" + "=" * 50)
    if postgres_ok and mongo_ok:
        print("🎉 All database tests passed!")
        print("\n📋 Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run FastAPI: uvicorn app.main:app --reload --port 8000")
        print("3. Test endpoints: http://localhost:8000/health")
        return True
    else:
        print("❌ Some tests failed. Check the error messages above.")
        return False

if __name__ == "__main__":
    main()
