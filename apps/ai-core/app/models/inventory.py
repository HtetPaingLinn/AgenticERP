from sqlalchemy import Column, String, Integer, Text
from sqlalchemy.types import DECIMAL as Decimal
from .base import BaseModel

class InventoryItem(BaseModel):
    __tablename__ = "inventory_items"
    
    sku = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50), nullable=False)
    unit_price = Column(Decimal(10, 2), nullable=False)
    quantity_in_stock = Column(Integer, default=0)
    reorder_level = Column(Integer, default=10)
    supplier = Column(String(100))
    location = Column(String(100))
