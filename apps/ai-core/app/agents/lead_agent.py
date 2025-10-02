from typing import Dict, Any, List, Optional
import asyncio
import random
from .base_agent import BaseAgent

class LeadAgent(BaseAgent):
    """Lead Agent for handling general ERP queries with mock responses"""
    
    def __init__(self):
        super().__init__(
            name="LeadAgent",
            description="Primary agent for handling ERP queries, financial data, and business intelligence"
        )
        
        # Mock responses for different query types
        self.mock_responses = {
            "revenue": [
                "Revenue last quarter is $120,000.",
                "Total revenue for this quarter: $120,000 (15% increase from last quarter).",
                "Q3 revenue stands at $120,000 with strong growth in enterprise sales."
            ],
            "sales": [
                "Total sales this month: $45,000 across 23 transactions.",
                "Sales performance is up 12% with $45,000 in monthly revenue.",
                "Current month sales: $45,000 from 23 successful deals."
            ],
            "inventory": [
                "Current inventory: 150 items in stock, 12 items below reorder level.",
                "Inventory status: 150 total items, with laptops and office supplies running low.",
                "Stock levels: 150 items available, recommend restocking electronics category."
            ],
            "invoices": [
                "Outstanding invoices: 8 pending ($15,000 total), 3 overdue ($4,500).",
                "Invoice summary: 8 pending payments totaling $15,000, 3 overdue requiring attention.",
                "Current invoices: $15,000 pending collection, $4,500 overdue (3 invoices)."
            ],
            "customers": [
                "Active customers: 45 accounts, 12 new acquisitions this quarter.",
                "Customer base: 45 active accounts with strong retention rate of 94%.",
                "Customer metrics: 45 active, 12 new this quarter, high satisfaction scores."
            ]
        }
    
    def get_capabilities(self) -> List[str]:
        """Return LeadAgent capabilities"""
        return [
            "Financial data analysis",
            "Revenue reporting", 
            "Sales metrics",
            "Inventory management",
            "Invoice tracking",
            "Customer analytics",
            "Business intelligence queries"
        ]
    
    async def process_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process query and return mock response based on keywords"""
        
        # Simulate processing time
        await asyncio.sleep(0.5)
        
        query_lower = query.lower()
        
        # Determine response category based on keywords
        response_category = "general"
        response_text = "I can help you with ERP queries. Try asking about revenue, sales, inventory, invoices, or customers."
        
        if any(word in query_lower for word in ["revenue", "income", "earnings", "profit"]):
            response_category = "revenue"
            response_text = random.choice(self.mock_responses["revenue"])
            
        elif any(word in query_lower for word in ["sales", "selling", "deals", "transactions"]):
            response_category = "sales"
            response_text = random.choice(self.mock_responses["sales"])
            
        elif any(word in query_lower for word in ["inventory", "stock", "items", "products"]):
            response_category = "inventory"
            response_text = random.choice(self.mock_responses["inventory"])
            
        elif any(word in query_lower for word in ["invoice", "billing", "payment", "outstanding"]):
            response_category = "invoices"
            response_text = random.choice(self.mock_responses["invoices"])
            
        elif any(word in query_lower for word in ["customer", "client", "account", "retention"]):
            response_category = "customers"
            response_text = random.choice(self.mock_responses["customers"])
        
        # Simulate tool usage and data retrieval
        tools_used = []
        if response_category != "general":
            tools_used = [f"database_query_{response_category}", "vector_search"]
        
        return {
            "agent": self.name,
            "response": response_text,
            "category": response_category,
            "confidence": random.uniform(0.85, 0.98),
            "tools_used": tools_used,
            "processing_time_ms": 500,
            "context": context or {},
            "suggestions": self._get_suggestions(response_category)
        }
    
    def _get_suggestions(self, category: str) -> List[str]:
        """Get follow-up suggestions based on response category"""
        suggestions_map = {
            "revenue": [
                "Show revenue breakdown by product category",
                "Compare with previous quarter",
                "Generate revenue forecast"
            ],
            "sales": [
                "Show top performing sales reps",
                "Analyze sales by region",
                "View sales pipeline"
            ],
            "inventory": [
                "Show items below reorder level",
                "Generate purchase orders",
                "View inventory by location"
            ],
            "invoices": [
                "Send payment reminders",
                "Generate aging report",
                "View invoice details"
            ],
            "customers": [
                "Show customer satisfaction scores",
                "View customer lifetime value",
                "Generate customer reports"
            ],
            "general": [
                "Ask about revenue this quarter",
                "Check inventory levels",
                "View outstanding invoices"
            ]
        }
        
        return suggestions_map.get(category, suggestions_map["general"])
