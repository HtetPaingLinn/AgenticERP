from typing import Dict, Any, Optional
from .base_agent import BaseAgent
import os
import re
import json
from openai import OpenAI

from ..services.gmail_service import get_gmail_service, fetch_emails
from ..utils.phishing_detector import analyze_email

# Global session memory for GmailAgent (in-memory; use Redis/DB for production)
sessions = {}

class GmailAgent(BaseAgent):
    def __init__(self):
        super().__init__("Gmail Agent", "Handles Gmail scanning, phishing analysis, and professional reply generation.")

    def get_capabilities(self) -> list[str]:
        return ["gmail_scan", "email_analysis", "draft_reply"]

    async def process_query(self, query: str, session_id: str = None, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not session_id:
            session_id = "default_session"
        
        # Initialize session if new
        if session_id not in sessions:
            sessions[session_id] = {
                'analyzed_emails': [],
                'last_scan': None,
                'chat_history': []
            }
        
        session = sessions[session_id]
        
        # Detect if this is a follow-up (e.g., reply/draft request)
        is_followup = any(word in query.lower() for word in ['reply', 'draft', 'respond', 'better reply'])
        
        if is_followup and session['last_scan']:
            # Use stored context from last scan
            analyzed_emails = session['last_scan']['analyzed_emails']
            num_emails = 1  # Focus on last email
            message = "Using previous scan context for reply generation."
        else:
            # Parse number of emails from query
            num_match = re.search(r'(\d+)', query.lower())
            num_emails = int(num_match.group(1)) if num_match else 10
            
            try:
                service = get_gmail_service()
                emails = fetch_emails(service, num_emails)
                
                analyzed_emails = []
                for email in emails:
                    analysis = analyze_email(email)
                    # Only generate draft if low risk
                    draft_reply = None
                    if analysis.get('risk_level') == 'low':
                        draft_reply = self.generate_response(email, analysis)
                    else:
                        draft_reply = "Draft skipped: High risk email. Review manually."
                    
                    analyzed_emails.append({
                        'email': email,
                        'analysis': analysis,
                        'draft_reply': draft_reply
                    })
                
                # Store in session
                session['last_scan'] = {
                    'analyzed_emails': analyzed_emails,
                    'num_processed': len(emails)
                }
                session['chat_history'].append({'query': query, 'response': analyzed_emails})
                
                message = f"Processed {len(emails)} emails successfully."
            except Exception as e:
                return {
                    'success': False,
                    'error': str(e),
                    'message': "Failed to process Gmail query."
                }
        
        # For follow-up, generate/improve reply on last email if available
        if is_followup and analyzed_emails:
            last_email_data = analyzed_emails[-1]
            if last_email_data['draft_reply'] and 'skipped' not in last_email_data['draft_reply']:
                # Improve existing draft
                improved_reply = self.improve_reply(last_email_data['email'], last_email_data['analysis'], last_email_data['draft_reply'])
                last_email_data['draft_reply'] = improved_reply
                message = "Generated improved professional reply based on previous scan."
            else:
                message = "Cannot generate reply: No safe email or draft available from previous scan."
        
        return {
            'success': True,
            'analyzed_emails': analyzed_emails,
            'num_processed': len(analyzed_emails),
            'message': message,
            'session_id': session_id
        }

    def generate_response(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        system_prompt = '''You are a professional email assistant. Generate a structured, polite, and concise email reply.

Respond in this exact JSON format:
{
  "subject": "Suggested reply subject",
  "greeting": "Dear [Name/Sender],",
  "body": "Main body content (professional, under 150 words)",
  "closing": "Best regards,\\nYour Name",
  "tone": "professional | friendly | formal"
}

Ensure the reply addresses the email content appropriately, follows email etiquette, and considers the analysis provided.'''

        user_prompt = f'''Email details:
Subject: {email['subject']}
From: {email['sender']}
Body: {email['body'][:2000]}

Analysis: {analysis.get('summary', '')}

Generate the reply based on this.'''

        client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1"
        )
        
        try:
            response = client.chat.completions.create(
                model="gpt-oss-20b",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.5,
                max_tokens=600
            )
            content = response.choices[0].message.content.strip()
            # Try to parse JSON for structure; fallback to text
            try:
                structured = json.loads(content)
                return json.dumps(structured, indent=2)
            except json.JSONDecodeError:
                return content
        except Exception as e:
            return f"Error generating response: {str(e)}"

    def improve_reply(self, email: Dict[str, str], analysis: Dict[str, Any], existing_draft: str) -> str:
        system_prompt = '''You are an email refinement expert. Improve the given draft to make it more professional, concise, and effective.

Keep the same JSON structure as input.
Enhance tone, clarity, and etiquette while preserving key points.'''

        user_prompt = f'''Original Email:
Subject: {email['subject']}
From: {email['sender']}
Body: {email['body'][:2000]}

Analysis: {analysis.get('summary', '')}

Existing Draft: {existing_draft}

Improve this draft.'''

        client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1"
        )
        
        try:
            response = client.chat.completions.create(
                model="gpt-oss-20b",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=600
            )
            content = response.choices[0].message.content.strip()
            try:
                structured = json.loads(content)
                return json.dumps(structured, indent=2)
            except json.JSONDecodeError:
                return content
        except Exception as e:
            return existing_draft  # Fallback to original