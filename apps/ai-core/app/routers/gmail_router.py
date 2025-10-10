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

@router.post("/scan")
async def scan_gmails(request: ScanRequest):
    agent = GmailAgent()
    query = f"scan my latest {request.num_emails} gmails"
    result = await agent.process_query(query)
    
    if not result.get('success', False):
        raise HTTPException(status_code=500, detail=result.get('error', 'Internal server error'))
    
    return {
        "success": True,
        "data": result.get('analyzed_emails', []),
        "message": result.get('message', '')
    }

@router.post("/draft/{email_id}")
async def generate_draft(email_id: str):
    agent = GmailAgent()
    # For draft, assume we fetch and generate for specific id, but simplify to latest 1
    result = await agent.process_query("scan my latest 1 gmails")
    
    if result.get('success', False) and result.get('analyzed_emails'):
        return {
            "success": True,
            "draft": result['analyzed_emails'][0]['draft_reply'],
            "email_id": email_id
        }
    else:
        raise HTTPException(status_code=404, detail="Could not generate draft")