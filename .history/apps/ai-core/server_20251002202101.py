#!/usr/bin/env python3
"""
Agentic ERP AI Core Server
"""
import uvicorn
import sys
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import uuid
import time
from datetime import datetime

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Create FastAPI app
app = FastAPI(
    title="Agentic ERP AI Core", 
    version="1.0.0",
    description="AI-powered ERP system with RAG pipeline"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import AI components
try:
    from agents import LeadAgent
    from tools import DatabaseTool, VectorSearchTool
    
    # Initialize components
    lead_agent = LeadAgent()
    db_tool = DatabaseTool()
    vector_tool = VectorSearchTool()
    
    print("✅ AI components loaded successfully")
    ai_available = True
    
except Exception as e:
    print(f"❌ AI components failed to load: {e}")
    ai_available = False

# Initialize auth availability
auth_available = False

# Import authentication router
try:
    from routers.auth import router as auth_router
    app.include_router(auth_router)
    print("✅ Authentication router loaded successfully")
    auth_available = True
except Exception as e:
    print(f"❌ Authentication router failed to load: {e}")
    auth_available = False

# Basic endpoints
@app.get("/")
def root():
    return {
        "message": "Agentic ERP AI Core", 
        "status": "running", 
        "ai_available": ai_available,
        "auth_available": auth_available
    }

@app.get("/health")
def health():
    return {
        "status": "ok", 
        "ai_available": ai_available,
        "auth_available": auth_available
    }

# AI endpoints
@app.get("/ai/status")
async def ai_status():
    if not ai_available:
        raise HTTPException(status_code=503, detail="AI components not available")
    
    return {
        "status": "operational",
        "agents_available": ["LeadAgent"],
        "tools_available": ["DatabaseTool", "VectorSearchTool"],
        "database_connected": True,
        "vector_search_enabled": True
    }

@app.post("/ai/chat")
async def ai_chat(request: Dict[str, Any]):
    if not ai_available:
        raise HTTPException(status_code=503, detail="AI components not available")
    
    try:
        message = request.get("message", "")
        user_id = request.get("user_id", 1)
        session_id = request.get("session_id", str(uuid.uuid4()))
        
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")
        
        start_time = time.time()
        
        # Log conversation
        await db_tool.log_conversation(
            session_id=session_id,
            user_id=user_id,
            message={
                "role": "user",
                "content": message,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        
        # Process with agent
        agent_response = await lead_agent.process_query(message)
        
        # Log agent action
        await db_tool.log_agent_action(
            session_id=session_id,
            agent_name=lead_agent.name,
            action={
                "query": message,
                "response": agent_response["response"],
                "tools_used": agent_response["tools_used"],
                "confidence": agent_response["confidence"]
            }
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return {
            "response": agent_response["response"],
            "agent": agent_response["agent"],
            "session_id": session_id,
            "category": agent_response["category"],
            "confidence": agent_response["confidence"],
            "tools_used": agent_response["tools_used"],
            "processing_time_ms": processing_time,
            "suggestions": agent_response["suggestions"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")

@app.get("/ai/search")
async def ai_search(query: str, top_k: int = 3):
    if not ai_available:
        raise HTTPException(status_code=503, detail="AI components not available")
    
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        results = await vector_tool.search(query=query, top_k=top_k)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector search failed: {str(e)}")

@app.get("/ai/agents")
async def get_agents():
    if not ai_available:
        raise HTTPException(status_code=503, detail="AI components not available")
    
    return [{
        "name": lead_agent.name,
        "description": lead_agent.description,
        "capabilities": lead_agent.get_capabilities(),
        "created_at": lead_agent.created_at.isoformat()
    }]

def main():
    print("🤖 Starting Agentic ERP AI Core Server...")
    print("📍 Server: http://localhost:8000")
    print("📖 API Docs: http://localhost:8000/docs")
    print("🧠 AI Chat: http://localhost:8000/ai/chat")
    print("📊 AI Status: http://localhost:8000/ai/status")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == "__main__":
    main()
