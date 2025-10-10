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

    async def process_query(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        session_id = context.get('session_id', 'default_session') if context else 'default_session'
        
        # Initialize session if new
        if session_id not in sessions:
            sessions[session_id] = {
                'analyzed_emails': [],
                'last_scan': None,
                'chat_history': [],
                'current_email': None  # Track focused email
            }
        
        session = sessions[session_id]
        
        query_lower = query.lower()
        
        # Detect intent: scan, info about specific email, reply/draft, or general
        is_scan = 'scan' in query_lower or re.search(r'(\d+)', query_lower)
        is_info_query = any(word in query_lower for word in ['tell me more', 'about this email', 'details on', 'summarize this'])
        is_reply_query = any(word in query_lower for word in ['reply', 'draft', 'respond', 'better reply'])
        
        # Check if query references a specific email (by subject/sender snippet)
        email_ref_match = re.search(r'(?:"([^"]+)"|(\w+.*\w+))', query_lower)
        referenced_subject = email_ref_match.group(1) or email_ref_match.group(2) if email_ref_match else ''
        
        if (is_info_query or is_reply_query or referenced_subject) and session['last_scan']:
            # Use stored context; focus on matching or last email
            analyzed_emails = session['last_scan']['analyzed_emails']
            
            # Find specific email if referenced
            if referenced_subject:
                target_email = next((e for e in analyzed_emails if referenced_subject in e['email']['subject'].lower() or referenced_subject in e['email']['sender'].lower()), analyzed_emails[-1])
                session['current_email'] = target_email
                analyzed_emails = [target_email]  # Focus response on this one
                message = f"Found and analyzing specific email: {target_email['email']['subject'][:50]}..."
            else:
                # Default to last or current focused email
                if session['current_email']:
                    analyzed_emails = [session['current_email']]
                    message = "Using focused email from session."
                else:
                    analyzed_emails = [analyzed_emails[-1]]
                    message = "Using last scanned email from session."
            
            # For info queries, expand summary without generating draft
            if is_info_query:
                target = analyzed_emails[0]
                expanded_info = self.get_email_details(target['email'], target['analysis'])
                return {
                    'success': True,
                    'analyzed_emails': analyzed_emails,
                    'expanded_info': expanded_info,
                    'message': message,
                    'session_id': session_id
                }
            
            # For reply, generate/improve if low risk
            if is_reply_query:
                target = analyzed_emails[0]
                if target['analysis'].get('risk_level') == 'low':
                    if target.get('draft_reply') and 'skipped' not in str(target['draft_reply']):
                        improved_reply = self.improve_reply(target['email'], target['analysis'], target['draft_reply'])
                        target['draft_reply'] = improved_reply
                        message = "Generated improved professional reply for the focused email."
                    else:
                        target['draft_reply'] = self.generate_response(target['email'], target['analysis'])
                        message = "Generated new professional reply for the focused email."
                else:
                    message = "Cannot generate reply: High risk email. Review manually."
        else:
            # New scan
            num_match = re.search(r'(\d+)', query_lower)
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
                
                # Store in session (focus on last for new scans)
                session['last_scan'] = {
                    'analyzed_emails': analyzed_emails,
                    'num_processed': len(emails)
                }
                session['current_email'] = analyzed_emails[-1] if analyzed_emails else None
                session['chat_history'].append({'query': query, 'response': analyzed_emails})
                
                message = f"Scanned and processed {len(emails)} new emails. Focused on the latest."
            except Exception as e:
                return {
                    'success': False,
                    'error': str(e),
                    'message': "Failed to process Gmail query."
                }
        
        return {
            'success': True,
            'analyzed_emails': analyzed_emails,
            'num_processed': len(analyzed_emails),
            'message': message,
            'session_id': session_id
        }

    def get_email_details(self, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        '''Generate detailed summary for informational queries.'''
        body_preview = (email.get('body', '') or '')[:200]
        details = f"""
Email Details:
- Subject: {email['subject']}
- Sender: {email['sender']}
- Preview: {body_preview}...

Analysis:
{analysis['summary']}
Risk: {analysis['risk_level']} ({analysis['recommendation']})

Key Points:
- If low risk: Safe to engage.
- If high risk: Potential phishing—do not click links or share info.
"""
        return details.strip()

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