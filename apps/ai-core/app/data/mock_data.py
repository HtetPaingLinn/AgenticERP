from datetime import datetime, timedelta
from typing import Dict, List, Any
from ..models.erp_models import *
import random

class MockDataStore:
    def __init__(self):
        self.customers: Dict[int, Customer] = {}
        self.products: Dict[int, Product] = {}
        self.inventory: Dict[int, InventoryItem] = {}
        self.sales_orders: Dict[int, SalesOrder] = {}
        self.transactions: Dict[int, Transaction] = {}
        self.employees: Dict[int, Employee] = {}
        self.suppliers: Dict[int, Supplier] = {}
        
        # Auto-increment IDs
        self.next_customer_id = 1
        self.next_product_id = 1
        self.next_inventory_id = 1
        self.next_order_id = 1
        self.next_transaction_id = 1
        self.next_employee_id = 1
        self.next_supplier_id = 1
        
        # Initialize with sample data
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with sample data for testing"""
        
        # Sample Customers
        sample_customers = [
            {"name": "Acme Corporation", "email": "contact@acme.com", "phone": "+1-555-0101", 
             "address": "123 Business St", "city": "New York", "country": "USA", "status": CustomerStatus.ACTIVE},
            {"name": "Tech Solutions Inc", "email": "info@techsolutions.com", "phone": "+1-555-0102", 
             "address": "456 Tech Ave", "city": "San Francisco", "country": "USA", "status": CustomerStatus.ACTIVE},
            {"name": "Global Enterprises", "email": "sales@global.com", "phone": "+1-555-0103", 
             "address": "789 Global Blvd", "city": "Chicago", "country": "USA", "status": CustomerStatus.PROSPECT},
            {"name": "Innovation Labs", "email": "hello@innovation.com", "phone": "+1-555-0104", 
             "address": "321 Innovation Dr", "city": "Austin", "country": "USA", "status": CustomerStatus.ACTIVE},
            {"name": "Future Systems", "email": "contact@future.com", "phone": "+1-555-0105", 
             "address": "654 Future Ln", "city": "Seattle", "country": "USA", "status": CustomerStatus.INACTIVE}
        ]
        
        for customer_data in sample_customers:
            customer = Customer(
                id=self.next_customer_id,
                created_at=datetime.now() - timedelta(days=random.randint(1, 365)),
                updated_at=datetime.now(),
                **customer_data
            )
            self.customers[self.next_customer_id] = customer
            self.next_customer_id += 1
        
        # Sample Suppliers
        sample_suppliers = [
            {"name": "Electronics Supplier Co", "contact_person": "John Smith", "email": "john@electronics.com", 
             "phone": "+1-555-0201", "address": "100 Supply St", "city": "Los Angeles", "country": "USA"},
            {"name": "Fashion Wholesale", "contact_person": "Jane Doe", "email": "jane@fashion.com", 
             "phone": "+1-555-0202", "address": "200 Fashion Ave", "city": "Miami", "country": "USA"},
            {"name": "Food Distributors", "contact_person": "Bob Johnson", "email": "bob@food.com", 
             "phone": "+1-555-0203", "address": "300 Food Blvd", "city": "Denver", "country": "USA"}
        ]
        
        for supplier_data in sample_suppliers:
            supplier = Supplier(
                id=self.next_supplier_id,
                created_at=datetime.now() - timedelta(days=random.randint(1, 180)),
                **supplier_data
            )
            self.suppliers[self.next_supplier_id] = supplier
            self.next_supplier_id += 1
        
        # Sample Products
        sample_products = [
            {"name": "Wireless Headphones", "description": "High-quality wireless headphones with noise cancellation", 
             "category": ProductCategory.ELECTRONICS, "price": 199.99, "cost": 120.00, "sku": "WH-001", "supplier_id": 1},
            {"name": "Smart Watch", "description": "Fitness tracking smartwatch with heart rate monitor", 
             "category": ProductCategory.ELECTRONICS, "price": 299.99, "cost": 180.00, "sku": "SW-002", "supplier_id": 1},
            {"name": "Cotton T-Shirt", "description": "100% organic cotton t-shirt in various colors", 
             "category": ProductCategory.CLOTHING, "price": 29.99, "cost": 15.00, "sku": "TS-003", "supplier_id": 2},
            {"name": "Denim Jeans", "description": "Classic fit denim jeans", 
             "category": ProductCategory.CLOTHING, "price": 79.99, "cost": 40.00, "sku": "DJ-004", "supplier_id": 2},
            {"name": "Coffee Beans", "description": "Premium arabica coffee beans - 1kg bag", 
             "category": ProductCategory.FOOD, "price": 24.99, "cost": 12.00, "sku": "CB-005", "supplier_id": 3},
            {"name": "Laptop Stand", "description": "Adjustable aluminum laptop stand", 
             "category": ProductCategory.ELECTRONICS, "price": 49.99, "cost": 25.00, "sku": "LS-006", "supplier_id": 1},
            {"name": "Yoga Mat", "description": "Non-slip yoga mat with carrying strap", 
             "category": ProductCategory.SPORTS, "price": 39.99, "cost": 20.00, "sku": "YM-007", "supplier_id": 2},
            {"name": "Desk Lamp", "description": "LED desk lamp with adjustable brightness", 
             "category": ProductCategory.HOME, "price": 59.99, "cost": 30.00, "sku": "DL-008", "supplier_id": 1}
        ]
        
        for product_data in sample_products:
            product = Product(
                id=self.next_product_id,
                created_at=datetime.now() - timedelta(days=random.randint(1, 180)),
                updated_at=datetime.now(),
                **product_data
            )
            self.products[self.next_product_id] = product
            
            # Create corresponding inventory item
            inventory_item = InventoryItem(
                id=self.next_inventory_id,
                product_id=self.next_product_id,
                quantity=random.randint(10, 100),
                reserved_quantity=random.randint(0, 5),
                reorder_level=random.randint(5, 20),
                warehouse_location=f"A{random.randint(1,5)}-{random.randint(1,10)}",
                last_updated=datetime.now()
            )
            self.inventory[self.next_inventory_id] = inventory_item
            
            self.next_product_id += 1
            self.next_inventory_id += 1
        
        # Sample Employees
        sample_employees = [
            {"employee_id": "EMP001", "first_name": "Alice", "last_name": "Johnson", "email": "alice@company.com", 
             "phone": "+1-555-0301", "department": "Sales", "position": "Sales Manager", "salary": 75000, 
             "hire_date": datetime.now() - timedelta(days=365)},
            {"employee_id": "EMP002", "first_name": "Bob", "last_name": "Smith", "email": "bob@company.com", 
             "phone": "+1-555-0302", "department": "Engineering", "position": "Software Engineer", "salary": 85000, 
             "hire_date": datetime.now() - timedelta(days=200)},
            {"employee_id": "EMP003", "first_name": "Carol", "last_name": "Davis", "email": "carol@company.com", 
             "phone": "+1-555-0303", "department": "Finance", "position": "Accountant", "salary": 65000, 
             "hire_date": datetime.now() - timedelta(days=150)},
            {"employee_id": "EMP004", "first_name": "David", "last_name": "Wilson", "email": "david@company.com", 
             "phone": "+1-555-0304", "department": "HR", "position": "HR Specialist", "salary": 60000, 
             "hire_date": datetime.now() - timedelta(days=100)}
        ]
        
        for employee_data in sample_employees:
            employee = Employee(
                id=self.next_employee_id,
                created_at=datetime.now() - timedelta(days=random.randint(1, 365)),
                updated_at=datetime.now(),
                **employee_data
            )
            self.employees[self.next_employee_id] = employee
            self.next_employee_id += 1
        
        # Sample Transactions
        transaction_categories = ["Office Supplies", "Marketing", "Travel", "Software", "Equipment", "Sales Revenue", "Consulting"]
        for i in range(20):
            transaction_type = random.choice([TransactionType.INCOME, TransactionType.EXPENSE])
            amount = random.uniform(100, 5000)
            category = random.choice(transaction_categories)
            
            transaction = Transaction(
                id=self.next_transaction_id,
                type=transaction_type,
                amount=round(amount, 2),
                description=f"{transaction_type.value.title()} - {category}",
                category=category,
                date=datetime.now() - timedelta(days=random.randint(1, 90)),
                reference=f"TXN-{self.next_transaction_id:04d}",
                created_at=datetime.now() - timedelta(days=random.randint(1, 90))
            )
            self.transactions[self.next_transaction_id] = transaction
            self.next_transaction_id += 1
        
        # Sample Sales Orders
        for i in range(5):
            customer_id = random.choice(list(self.customers.keys()))
            order_items = []
            subtotal = 0
            
            # Add 1-3 items to each order
            for _ in range(random.randint(1, 3)):
                product_id = random.choice(list(self.products.keys()))
                product = self.products[product_id]
                quantity = random.randint(1, 5)
                unit_price = product.price
                total_price = quantity * unit_price
                
                order_items.append(OrderItem(
                    product_id=product_id,
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price
                ))
                subtotal += total_price
            
            tax_amount = subtotal * 0.1  # 10% tax
            total_amount = subtotal + tax_amount
            
            order = SalesOrder(
                id=self.next_order_id,
                customer_id=customer_id,
                order_date=datetime.now() - timedelta(days=random.randint(1, 30)),
                status=random.choice(list(OrderStatus)),
                items=order_items,
                subtotal=round(subtotal, 2),
                tax_amount=round(tax_amount, 2),
                total_amount=round(total_amount, 2),
                notes=f"Order #{self.next_order_id}",
                created_at=datetime.now() - timedelta(days=random.randint(1, 30)),
                updated_at=datetime.now()
            )
            self.sales_orders[self.next_order_id] = order
            self.next_order_id += 1

# Global instance
mock_db = MockDataStore()
