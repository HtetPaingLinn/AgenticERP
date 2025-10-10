import os
import re
from typing import Dict
from openai import OpenAI

def analyze_email_with_llm(email: Dict) -> Dict:
    '''Use LLM to analyze email for phishing risk with detailed reasoning.'''
    body = email.get('body', '')[:2000]  # Limit to 2000 chars
    sender = email.get('sender', '')
    subject = email.get('subject', '')
    
    system_prompt = '''You are an expert email security analyst. Analyze emails for phishing, spam, and security threats.

Return a JSON response with these exact fields:
{
  "is_phishing": true/false,
  "risk_level": "high" or "low",
  "confidence": "high" or "medium" or "low",
  "indicators": ["list", "of", "risk", "indicators"],
  "recommendation": "safe_to_reply" or "review_manually" or "mark_as_spam"
}

Consider:
1. Sender domain authenticity
2. Suspicious links or attachments
3. Urgent/threatening language
4. Grammar and spelling errors
5. Requests for sensitive information
6. Domain mismatches'''

    user_prompt = f'''Analyze this email for phishing/security risks:

Subject: {subject}
From: {sender}
Body: {body}

Provide your analysis in the JSON format specified.'''

    try:
        client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1"
        )
        
        response = client.chat.completions.create(
            model="gpt-oss-20b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,  # Lower temperature for more consistent analysis
            max_tokens=500
        )
        
        content = response.choices[0].message.content
        if not content:
            return fallback_heuristic_analysis(email)
        
        # Try to parse JSON response
        import json
        try:
            result = json.loads(content.strip())
            
            # Build summary from LLM analysis
            indicators_text = ', '.join(result.get('indicators', [])[:3])
            summary = f"Risk level: {result.get('risk_level', 'unknown')} (phishing: {result.get('is_phishing', False)}). "
            if indicators_text:
                summary += f"Indicators: {indicators_text}. "
            summary += f"Subject: {subject[:50]}... Sender: {sender}"
            
            return {
                'risk_level': result.get('risk_level', 'low'),
                'confidence': result.get('confidence', 'medium'),
                'summary': summary,
                'is_phishing': result.get('is_phishing', False),
                'recommendation': result.get('recommendation', 'review_manually'),
                'indicators': result.get('indicators', [])
            }
        except json.JSONDecodeError:
            # If LLM doesn't return valid JSON, parse the text for keywords
            is_phish = 'high' in content.lower() or 'phishing' in content.lower() or 'suspicious' in content.lower()
            risk_level = 'high' if is_phish else 'low'
            return {
                'risk_level': risk_level,
                'confidence': 'medium',
                'summary': f"Risk level: {risk_level}. Subject: {subject[:50]}... Sender: {sender}",
                'is_phishing': is_phish,
                'recommendation': 'review_manually' if is_phish else 'safe_to_reply'
            }
            
    except Exception as e:
        print(f"⚠️ LLM analysis failed: {e}. Falling back to heuristics.")
        return fallback_heuristic_analysis(email)

def fallback_heuristic_analysis(email: Dict) -> Dict:
    '''Fallback heuristic-based phishing detection when LLM is unavailable.'''
    body = email.get('body', '').lower()
    sender = email.get('sender', '').lower()
    subject = email.get('subject', '').lower()
    
    text = f"{subject} {sender} {body}"
    
    # Check for suspicious keywords
    suspicious_keywords = [
        'urgent', 'account suspended', 'verify now', 'immediate action required',
        'click here', 'update your information', 'password reset', 'security alert',
        'confirm your identity', 'unusual activity', 'action required'
    ]
    
    keyword_matches = [kw for kw in suspicious_keywords if kw in text]
    
    # Check for suspicious domains
    suspicious_domains = ['.ru', '.cn', '.tk', '.xyz', '.top', '.ga', '.ml', '.gq']
    domain_matches = [domain for domain in suspicious_domains if domain in text]
    
    # Check sender domain (basic validation)
    trusted_domains = ['gmail.com', 'outlook.com', 'yahoo.com', 'hotmail.com', 'company.com']
    sender_suspicious = not any(domain in sender for domain in trusted_domains)
    
    # Calculate risk
    risk_score = 0
    risk_score += len(keyword_matches) * 2
    risk_score += len(domain_matches) * 3
    risk_score += 2 if sender_suspicious else 0
    
    is_phish = risk_score >= 4
    risk_level = 'high' if is_phish else 'low'
    
    indicators = []
    if keyword_matches:
        indicators.append(f"Suspicious keywords: {', '.join(keyword_matches[:2])}")
    if domain_matches:
        indicators.append(f"Suspicious domains: {', '.join(domain_matches[:2])}")
    if sender_suspicious:
        indicators.append("Unverified sender domain")
    
    summary = f"Risk level: {risk_level} (phishing: {is_phish}). "
    if indicators:
        summary += f"Indicators: {', '.join(indicators[:2])}. "
    summary += f"Subject: {subject[:50]}... Sender: {sender[:50]}"
    
    return {
        'risk_level': risk_level,
        'confidence': 'medium' if is_phish else 'high',
        'summary': summary,
        'is_phishing': is_phish,
        'recommendation': 'review_manually' if is_phish else 'safe_to_reply',
        'indicators': indicators
    }

def analyze_email(email: Dict) -> Dict:
    '''Main entry point: analyze email for phishing using LLM with heuristic fallback.'''
    return analyze_email_with_llm(email)