from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from base64 import urlsafe_b64decode
import os
from typing import List, Dict, Any

def get_gmail_service() -> Any:
    '''Get authenticated Gmail service using refresh token from env.'''
    client_id = os.getenv('GMAIL_CLIENT_ID')
    client_secret = os.getenv('GMAIL_CLIENT_SECRET')
    refresh_token = os.getenv('GMAIL_REFRESH_TOKEN')
    
    if not all([client_id, client_secret, refresh_token]):
        raise ValueError('Gmail credentials not set in environment variables.')
    
    creds = Credentials(
        None,
        refresh_token=refresh_token,
        client_id=client_id,
        client_secret=client_secret,
        token_uri='https://oauth2.googleapis.com/token',
        scopes=['https://www.googleapis.com/auth/gmail.readonly']
    )
    
    # Refresh if expired
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    
    return build('gmail', 'v1', credentials=creds)

def fetch_emails(service: Any, num_emails: int = 10) -> List[Dict]:
    '''Fetch the latest num_emails from inbox.'''
    try:
        results = service.users().messages().list(
            userId='me', 
            maxResults=num_emails,
            labelIds=['INBOX']
        ).execute()
        
        messages = results.get('messages', [])
        email_list = []
        
        for msg in messages:
            txt = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
            payload = txt['payload']
            headers = payload['headers']
            
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
            
            body = ''
            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            body = urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        break
            elif 'data' in payload['body']:
                body = urlsafe_b64decode(payload['body']['data']).decode('utf-8')
            
            email_list.append({
                'id': msg['id'],
                'subject': subject,
                'sender': sender,
                'body': body[:1000]  # Truncate for safety
            })
        
        return email_list
    except Exception as e:
        raise Exception(f'Error fetching emails: {str(e)}')