from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime

class BaseAgent(ABC):
    """Base class for all ERP agents"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.created_at = datetime.utcnow()
        
    @abstractmethod
    async def process_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a user query and return a response"""
        pass
    
    def get_capabilities(self) -> List[str]:
        """Return list of agent capabilities"""
        return []
    
    def get_info(self) -> Dict[str, Any]:
        """Return agent information"""
        return {
            "name": self.name,
            "description": self.description,
            "capabilities": self.get_capabilities(),
            "created_at": self.created_at.isoformat()
        }
