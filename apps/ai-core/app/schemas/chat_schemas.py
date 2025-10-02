from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class ChatRequest(BaseModel):
    message: str = Field(..., description="User message/query")
    session_id: Optional[str] = Field(None, description="Conversation session ID")
    user_id: Optional[int] = Field(1, description="User ID")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

class ChatResponse(BaseModel):
    response: str = Field(..., description="Agent response")
    agent: str = Field(..., description="Agent that handled the query")
    session_id: str = Field(..., description="Session ID")
    category: str = Field(..., description="Query category")
    confidence: float = Field(..., description="Response confidence score")
    tools_used: List[str] = Field(default=[], description="Tools used by agent")
    processing_time_ms: int = Field(..., description="Processing time in milliseconds")
    suggestions: List[str] = Field(default=[], description="Follow-up suggestions")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AgentInfo(BaseModel):
    name: str
    description: str
    capabilities: List[str]
    created_at: str

class SystemStatus(BaseModel):
    status: str
    agents_available: List[str]
    tools_available: List[str]
    database_connected: bool
    vector_search_enabled: bool
