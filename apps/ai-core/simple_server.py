#!/usr/bin/env python3
"""
Simple FastAPI server without reload (avoids import string issues)
"""
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Agentic ERP AI Core", version="1.0.0")

@app.get("/")
def root():
    return {
        "message": "🎉 Agentic ERP AI Core is running!",
        "status": "ok",
        "version": "1.0.0"
    }

@app.get("/health")
def health():
    return {
        "status": "ok", 
        "message": "Server is healthy",
        "database": "not connected (minimal mode)"
    }

@app.get("/api/test")
def test_endpoint():
    return {
        "message": "✅ API is working perfectly!",
        "available_endpoints": [
            "GET / - Root endpoint",
            "GET /health - Health check",
            "GET /api/test - This test endpoint", 
            "GET /docs - Interactive API documentation",
            "GET /redoc - Alternative API documentation"
        ],
        "next_steps": [
            "Visit /docs for interactive API documentation",
            "Ready for Step 5: RAG Pipeline Implementation"
        ]
    }

@app.get("/status")
def status():
    return {
        "server": "running",
        "step": "4 - Database setup (minimal mode)",
        "next": "Step 5 - RAG Pipeline",
        "ready_for_next_step": True
    }

if __name__ == "__main__":
    print("🚀 Starting Simple Agentic ERP AI Core Server...")
    print("📍 Server: http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    print("🧪 Test: http://localhost:8000/api/test")
    print("📊 Status: http://localhost:8000/status")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    
    # Run without reload to avoid import string issues
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disabled to avoid warnings
        log_level="info"
    )
