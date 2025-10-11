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
        # Priority: scan query should be detected first
        is_scan = 'scan' in query_lower or 'fetch' in query_lower
        is_info_query = any(word in query_lower for word in ['tell me more', 'about this email', 'details on', 'summarize this', 'explain', 'why'])
        is_reply_query = any(word in query_lower for word in ['reply', 'draft', 'respond', 'better reply'])
        
        # Check if query references a specific email (by subject/sender snippet)
        email_ref_match = re.search(r'(?:"([^"]+)"|(\w+.*\w+))', query_lower)
        referenced_subject = next((g for g in [email_ref_match.group(1), email_ref_match.group(2)] if g), '') if email_ref_match else ''
        
        # Handle scan queries first (new scans)
        if is_scan:
            # New scan - fetch emails from Gmail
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
                
                # Generate conversational summary for scan
                llm_response = self.generate_llm_response(query, None, None, analyzed_emails, is_scan=True)
                
                return {
                    'success': True,
                    'analyzed_emails': analyzed_emails,
                    'response': llm_response,
                    'num_processed': len(emails),
                    'message': f"Scanned and processed {len(emails)} new emails.",
                    'session_id': session_id
                }
            except Exception as e:
                return {
                    'success': False,
                    'error': str(e),
                    'message': "Failed to process Gmail query."
                }
        
        # Handle follow-up queries (info, reply, etc.) using session context
        elif (is_info_query or is_reply_query or referenced_subject) and session['last_scan']:
            # Use stored context; focus on matching or last email
            analyzed_emails = session['last_scan']['analyzed_emails']
            
            # Find specific email if referenced
            if referenced_subject:
                target_email = next((e for e in analyzed_emails if referenced_subject in e['email']['subject'].lower() or referenced_subject in e['email']['sender'].lower()), analyzed_emails[-1])
                session['current_email'] = target_email
                analyzed_emails = [target_email]  # Focus response on this one
                base_message = f"Found and analyzing specific email: {target_email['email']['subject'][:50]}..."
            else:
                # Default to last or current focused email
                if session['current_email']:
                    analyzed_emails = [session['current_email']]
                    base_message = "Using focused email from session."
                else:
                    analyzed_emails = [analyzed_emails[-1]]
                    base_message = "Using last scanned email from session."
            
            target = analyzed_emails[0]
            
            # Use LLM for all follow-ups to generate natural responses
            if is_info_query:
                llm_response = self.generate_llm_explanation(query, target['email'], target['analysis'])
                return {
                    'success': True,
                    'analyzed_emails': analyzed_emails,
                    'response': llm_response,
                    'message': base_message,
                    'session_id': session_id
                }
            
            # For reply, generate/improve if low risk
            if is_reply_query:
                if target['analysis'].get('risk_level') == 'low':
                    if target.get('draft_reply') and 'skipped' not in str(target['draft_reply']):
                        improved_reply = self.improve_reply(target['email'], target['analysis'], target['draft_reply'])
                        target['draft_reply'] = improved_reply
                        llm_response = self.generate_llm_response(query, target['email'], target['analysis'], improved_reply, is_draft=True)
                    else:
                        draft_reply = self.generate_response(target['email'], target['analysis'])
                        target['draft_reply'] = draft_reply
                        llm_response = self.generate_llm_response(query, target['email'], target['analysis'], draft_reply, is_draft=True)
                    return {
                        'success': True,
                        'analyzed_emails': analyzed_emails,
                        'response': llm_response,
                        'draft': target['draft_reply'],
                        'message': base_message,
                        'session_id': session_id
                    }
                else:
                    llm_response = self.generate_llm_response(query, target['email'], target['analysis'], None, is_draft=False)
                    return {
                        'success': True,
                        'analyzed_emails': analyzed_emails,
                        'response': llm_response,
                        'message': "Cannot generate reply: High risk email. Review manually.",
                        'session_id': session_id
                    }
        
        # Default fallback
        return {
            'success': True,
            'response': "I can help you scan emails, explain risks, or draft replies. Try asking me to scan your latest emails!",
            'message': "No specific action detected. Please scan emails first or ask a follow-up question.",
            'session_id': session_id
        }

    def generate_llm_explanation(self, query: str, email: Dict[str, str], analysis: Dict[str, Any]) -> str:
        '''Use LLM to generate natural explanation for info queries.'''
        system_prompt = '''You are a helpful email analysis assistant. Provide clear, detailed explanations in natural language, like a modern AI chatbot (ChatGPT/Grok). Be conversational, accurate, and helpful. For risk explanations, break down why it's high/low risk based on the analysis.'''

        user_prompt = f'''User query: {query}

Email:
Subject: {email['subject']}
Sender: {email['sender']}
Body preview: {email['body'][:500]}...

Analysis: {analysis}

Explain in detail, focusing on the query. If asking about risk, explain indicators (e.g., sender, keywords, domains). Keep response engaging and under 300 words.'''

        return self._call_openai(system_prompt, user_prompt)

    def generate_llm_response(self, query: str, email: Optional[Dict[str, str]] = None, analysis: Optional[Dict[str, Any]] = None, draft: Optional[Any] = None, is_draft: bool = False, is_scan: bool = False) -> str:
        '''Use LLM for conversational responses.'''
        system_prompt = '''You are a smart email agent. Respond conversationally like ChatGPT or Grok. Be helpful, professional, and natural. For scans, summarize key findings. For drafts, present the structured draft clearly. For risks, explain simply.'''

        if is_scan:
            if draft is None:
                high_risk_count = 0
                low_risk_count = 0
                processed_count = 0
            else:
                high_risk_count = len([e for e in draft if e['analysis']['risk_level'] == 'high'])
                low_risk_count = len(draft) - high_risk_count
                processed_count = len(draft)
            user_prompt = f'''User scanned emails. Query: {query}

Summary: Processed {processed_count} emails. Risks: {high_risk_count} high, {low_risk_count} low.

Provide a conversational overview of the scan results, highlighting any high-risk emails and suggestions.'''
        elif is_draft:
            user_prompt = f'''User requested a draft reply. Query: {query}

Email: Subject - {email['subject'] if email else 'N/A'}, From - {email['sender'] if email else 'N/A'}

Draft:
{draft}

Present this draft professionally, explain why it's suitable, and offer to refine it.'''
        else:
            user_prompt = f'''User query: {query}

Email analysis: {analysis if analysis else 'No analysis available'}

Respond helpfully, explaining the risk or details as asked. Be conversational.'''

        return self._call_openai(system_prompt, user_prompt)

    def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        '''Helper to call OpenAI with error handling.'''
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
                temperature=0.7,
                max_tokens=5000 # Increased from 400 to avoid cutoff
            )
            content = response.choices[0].message.content
            return content.strip() if content else "No response generated."
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}. Please try again."

    def _call_openai_for_draft(self, system_prompt: str, user_prompt: str) -> str:
        '''Helper for draft generation with JSON parsing.'''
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
            content = response.choices[0].message.content
            if not content:
                return "No draft generated."
            content = content.strip()
            # Try to parse JSON for structure; fallback to text
            try:
                structured = json.loads(content)
                return json.dumps(structured, indent=2)
            except json.JSONDecodeError:
                return content
        except Exception as e:
            return f"Error generating response: {str(e)}"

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

        return self._call_openai_for_draft(system_prompt, user_prompt)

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

        return self._call_openai_for_draft(system_prompt, user_prompt)