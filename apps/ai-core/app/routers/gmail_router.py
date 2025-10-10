from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from ..agents.gmail_agent import GmailAgent

router = APIRouter(
    prefix="/gmail",
    tags=["gmail"],
    responses={404: {"description": "Not found"}},
)

class ScanRequest(BaseModel):
    num_emails: Optional[int] = 10
    session_id: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class DraftRequest(BaseModel):
    email_id: str
    session_id: Optional[str] = None

@router.post("/scan")
async def scan_gmails(request: ScanRequest):
    agent = GmailAgent()
    query = f"scan my latest {request.num_emails} gmails"
    context = {"session_id": request.session_id} if request.session_id else None
    result = await agent.process_query(query, context=context)
    
    if not result.get('success', False):
        raise HTTPException(status_code=500, detail=result.get('error', 'Internal server error'))
    
    return {
        "success": True,
        "data": result.get('analyzed_emails', []),
        "message": result.get('message', ''),
        "response": result.get('response', ''),  # Include LLM conversational response
        "session_id": result.get('session_id')
    }

@router.post("/chat")
async def chat_with_gmail_agent(request: ChatRequest):
    """
    Chat endpoint for conversational follow-up questions about emails.
    This allows natural language queries like:
    - "scan my latest 10 gmails"
    - "explain why this is high risk"
    - "draft a reply to this email"
    - "tell me more about the sender"
    """
    agent = GmailAgent()
    context = {"session_id": request.session_id} if request.session_id else None
    
    result = await agent.process_query(request.message, context=context)
    
    if not result.get('success', False):
        raise HTTPException(status_code=500, detail=result.get('error', 'Internal server error'))
    
    return {
        "success": True,
        "response": result.get('response', ''),  # Conversational LLM response
        "data": result.get('analyzed_emails', []),  # Optional email data (for scans)
        "draft": result.get('draft', ''),  # Optional draft reply (for reply requests)
        "message": result.get('message', ''),
        "session_id": result.get('session_id')
    }

@router.post("/draft/{email_id}")
async def generate_draft(email_id: str, request: DraftRequest):
    agent = GmailAgent()
    # Use follow-up query with session
    query = "generate a better professional reply"
    context = {"session_id": request.session_id} if request.session_id else None
    result = await agent.process_query(query, context=context)
    
    if result.get('success', False) and result.get('analyzed_emails'):
        # Find the specific email if provided, else use last
        target_email = next((e for e in result['analyzed_emails'] if e['email']['id'] == email_id), result['analyzed_emails'][-1])
        return {
            "success": True,
            "draft": target_email['draft_reply'],
            "email_id": email_id,
            "session_id": result.get('session_id')
        }
    else:
        raise HTTPException(status_code=404, detail="Could not generate draft. Ensure a previous scan exists in session.")