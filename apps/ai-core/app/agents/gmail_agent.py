from typing import Dict, Any, Optional
from .base_agent import BaseAgent
import os
import re
from openai import OpenAI

from ..services.gmail_service import get_gmail_service, fetch_emails
from ..utils.phishing_detector import analyze_email

class GmailAgent(BaseAgent):
    def __init__(self):
        super().__init__("Gmail Agent", "Handles Gmail scanning, phishing analysis, and professional reply generation.")

    def get_capabilities(self) -> list[str]:
        return ["gmail_scan", "email_analysis", "draft_reply"]

    async def process_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # Parse number of emails from query
        num_match = re.search(r'(\d+)', query.lower())
        num_emails = int(num_match.group(1)) if num_match else 10
        
        try:
            service = get_gmail_service()
            emails = fetch_emails(service, num_emails)
            
            analyzed_emails = []
            for email in emails:
                analysis = analyze_email(email)
                draft_reply = self.generate_response(email, analysis)
                analyzed_emails.append({
                    'email': email,
                    'analysis': analysis,
                    'draft_reply': draft_reply
                })
            
            return {
                'success': True,
                'analyzed_emails': analyzed_emails,
                'num_processed': len(emails),
                'message': f"Processed {len(emails)} emails successfully."
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': "Failed to process Gmail query."
            }

    def generate_response(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        prompt = f'''You are a professional email assistant.
The user received the following email:

Subject: {email['subject']}
From: {email['sender']}
Body: {email['body']}

Analysis: {analysis['summary']}

Draft a polite, concise reply that addresses the content appropriately and follows best email etiquette. Keep it under 200 words.'''
        
        client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1"
        )
        
        try:
            response = client.chat.completions.create(
                model="gpt-oss-20b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=512
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating response: {str(e)}"