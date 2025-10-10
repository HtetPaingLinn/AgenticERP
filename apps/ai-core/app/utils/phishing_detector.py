def is_phishing(email_body: str, sender: str) -> bool:
    '''Heuristic detection for phishing emails.'''

    suspicious_keywords = [
        'urgent', 
        'account suspended', 
        'verify now', 
        'immediate action required',
        'click here',
        'update your information'
    ]
    
    body_lower = email_body.lower()
    if any(keyword in body_lower for keyword in suspicious_keywords):
        return True
    
    suspicious_domains = ['.ru', '.cn', '.tk', '.xyz', '.top']
    if any(domain in body_lower for domain in suspicious_domains):
        return True
    
    # Basic sender check
    if not sender.endswith('@gmail.com') and not sender.endswith('@company.com'):
        return True
    
    return False

def analyze_email(email: dict) -> dict:
    '''Analyze email for risks and return summary.'''

    body = email.get('body', '')
    sender = email.get('sender', '')
    subject = email.get('subject', '')
    
    risk_level = 'high' if is_phishing(body, sender) else 'low'
    summary = f"Risk level: {risk_level}. Subject: {subject}"
    
    return {
        'risk_level': risk_level,
        'summary': summary,
        'is_phishing': risk_level == 'high'
    }