import os
import json
from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

load_dotenv()

# Load environment variables
CLIENT_ID = os.getenv('GMAIL_CLIENT_ID')
CLIENT_SECRET = os.getenv('GMAIL_CLIENT_SECRET')

if not CLIENT_ID or not CLIENT_SECRET:
    print("Error: Set GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET in your .env file")
    exit(1)

# Scopes for Gmail API (adjust as needed)
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Create client config
client_config = {
    "installed": {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["http://localhost:8080/"],  # Matches your Google Cloud Console setup
    }
}

# Run OAuth flow
flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
creds = flow.run_local_server(port=8080, open_browser=True)

# Save credentials to file (optional, for persistence)
token_file = 'token.json'
if creds and hasattr(creds, 'refresh_token'):
    creds_dict = {
        'token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': 'https://oauth2.googleapis.com/token',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'scopes': SCOPES
    }
    with open(token_file, 'w') as f:
        json.dump(creds_dict, f)
    print(f"Credentials saved to {token_file}")
    print(f"Refresh Token: {creds.refresh_token}")
else:
    print("No refresh token obtained. Check the OAuth flow.")
