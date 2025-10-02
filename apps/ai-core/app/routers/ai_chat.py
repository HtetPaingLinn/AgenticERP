from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
import uuid
import time
from datetime import datetime

try:
    from ..schemas.chat_schemas import ChatRequest, ChatResponse, AgentInfo, SystemStatus
    from ..agents import LeadAgent
    from ..tools import DatabaseTool, VectorSearchTool
    from ..auth.models import AuthUser, UserRole
    from ..auth.auth import get_current_user, require_permission, require_role
except ImportError:
    from schemas.chat_schemas import ChatRequest, ChatResponse, AgentInfo, SystemStatus
    from agents import LeadAgent
    from tools import DatabaseTool, VectorSearchTool
    from auth.models import AuthUser, UserRole
    from auth.auth import get_current_user, require_permission, require_role

router = APIRouter(prefix="/ai", tags=["AI Chat"])

# Initialize agents and tools
lead_agent = LeadAgent()
db_tool = DatabaseTool()
vector_tool = VectorSearchTool()

@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    current_user: AuthUser = Depends(require_permission("chat:basic"))
):
    """Main chat endpoint for interacting with ERP agents"""
    
    start_time = time.time()
    
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Use authenticated user ID instead of request user_id
        user_id = current_user.id
        
        # Check if user has advanced chat permissions for complex queries
        has_advanced_chat = current_user.can("chat:advanced")
        
        # Log the conversation (mock)
        await db_tool.log_conversation(
            session_id=session_id,
            user_id=user_id,
            message={
                "role": "user",
                "content": request.message,
                "timestamp": datetime.utcnow().isoformat(),
                "user_role": current_user.role.value
            }
        )
        
        # Process query with LeadAgent
        # Pass user context for role-based responses
        context = request.context or {}
        context.update({
            "user_id": user_id,
            "user_role": current_user.role.value,
            "user_permissions": current_user.get_permissions(),
            "has_advanced_chat": has_advanced_chat
        })
        
        agent_response = await lead_agent.process_query(
            query=request.message,
            context=context
        )
        
        # Log agent action
        await db_tool.log_agent_action(
            session_id=session_id,
            agent_name=lead_agent.name,
            action={
                "query": request.message,
                "response": agent_response["response"],
                "tools_used": agent_response["tools_used"],
                "confidence": agent_response["confidence"]
            }
        )
        
        # Calculate processing time
        processing_time = int((time.time() - start_time) * 1000)
        
        return ChatResponse(
            response=agent_response["response"],
            agent=agent_response["agent"],
            session_id=session_id,
            category=agent_response["category"],
            confidence=agent_response["confidence"],
            tools_used=agent_response["tools_used"],
            processing_time_ms=processing_time,
            suggestions=agent_response["suggestions"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")

@router.get("/agents", response_model=list)
async def get_available_agents(current_user: AuthUser = Depends(get_current_user)):
    """Get list of available agents"""
    
    return [
        AgentInfo(
            name=lead_agent.name,
            description=lead_agent.description,
            capabilities=lead_agent.get_capabilities(),
            created_at=lead_agent.created_at.isoformat()
        )
    ]

@router.get("/agent/{agent_name}", response_model=AgentInfo)
async def get_agent_info(agent_name: str):
    """Get detailed information about a specific agent"""
    
    if agent_name.lower() == "leadagent":
        return AgentInfo(
            name=lead_agent.name,
            description=lead_agent.description,
            capabilities=lead_agent.get_capabilities(),
            created_at=lead_agent.created_at.isoformat()
        )
    else:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")

@router.get("/status", response_model=SystemStatus)
async def get_system_status(current_user: AuthUser = Depends(get_current_user)):
    """Get AI system status and capabilities"""
    
    return SystemStatus(
        status="operational",
        agents_available=["LeadAgent"],
        tools_available=["DatabaseTool", "VectorSearchTool"],
        database_connected=True,  # Mock status
        vector_search_enabled=True
    )

@router.get("/search")
async def vector_search(query: str, top_k: int = 3):
    """Perform vector search on knowledge base"""
    
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        results = await vector_tool.search(query=query, top_k=top_k)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector search failed: {str(e)}")

@router.get("/tools/database/{query_type}")
async def database_query(
    query_type: str,
    current_user: AuthUser = Depends(require_role(UserRole.FINANCE, UserRole.ADMIN))
):
    """Direct database query for testing"""
    
    try:
        result = await db_tool.execute_query(query_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")
