# Agentic ERP AI Core

FastAPI backend for the Agentic ERP system with RAG pipeline, AI agents, and database integration.

## Quick Start

```bash
# Install dependencies
pip install fastapi uvicorn python-dotenv

# Test RAG pipeline
python test_rag.py

# Start AI server
python server.py
```

## Project Structure

```
apps/ai-core/
├── app/                    # Main application package
│   ├── agents/            # AI agents (LeadAgent, BaseAgent)
│   ├── tools/             # Tools (DatabaseTool, VectorSearchTool)
│   ├── routers/           # API routes (ai_chat.py)
│   ├── schemas/           # Pydantic schemas (chat, mongo)
│   ├── models/            # SQLAlchemy models (User, Invoice, InventoryItem)
│   ├── db.py             # Database connections (PostgreSQL + MongoDB)
│   └── main.py           # Full FastAPI app with RAG integration
├── alembic/              # Database migrations
├── server.py            # Main AI-enabled server
├── simple_server.py     # Basic server (no AI)
├── test_rag.py          # RAG pipeline tests
└── requirements.txt     # Python dependencies
```

## Available Servers

### 1. Simple Server (Basic)
```bash
python simple_server.py
```
- ✅ Basic API endpoints
- ✅ No dependencies
- ✅ Health checks

### 2. AI Server (RAG-Enabled)
```bash
python server.py
```
- ✅ AI agents and tools
- ✅ RAG pipeline
- ✅ Vector search
- ✅ Database integration

## RAG Pipeline Components

### **Agents**
- **LeadAgent**: Primary ERP query handler with mock responses
- **BaseAgent**: Abstract base class for all agents

### **Tools**
- **DatabaseTool**: PostgreSQL/MongoDB access with mock data
- **VectorSearchTool**: Semantic search with mock knowledge base

### **API Endpoints**
- `POST /ai/chat` - Main chat interface
- `GET /ai/agents` - List available agents
- `GET /ai/status` - System status
- `GET /ai/search` - Vector search

## Testing & Running

### **Quick Tests**
```bash
# Test core functionality
python test_simple.py

# Test full chat pipeline  
python test_chat.py

# Test complete RAG pipeline
python test_rag.py
```

### **Start Server**
```bash
# AI-enabled server
python server.py

# Basic server (fallback)
python simple_server.py
```

### **Test Endpoints**
```bash
# Health check
curl http://localhost:8000/health

# AI Chat
curl -X POST http://localhost:8000/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is our revenue this quarter?"}'

# AI Status  
curl http://localhost:8000/ai/status
```

## Current Status

- ✅ Step 4: Database setup completed
- ✅ Step 5: RAG Pipeline implemented & tested
- ✅ All core components working (LeadAgent, DatabaseTool, VectorSearchTool)
- ✅ Chat endpoints functional
- 🔄 Step 6: Next.js API integration (ready to proceed)
- 🔄 Step 7: Command Cockpit UI
