# Gmail Agent

## Overview

The **Gmail Agent** is a new component of the Agentic ERP system that
allows users to:

- **Fetch** the latest N Gmail messages (5, 10, 15, 20, …).
- **Analyze** each message for phishing or harmful content.
- **Generate** a clean, professional draft reply using the OpenRouter
API with the `gpt-oss-20b` model.
- **Interact** through a modern, chat-style UI.

## Architecture


┌───────────────────────┐ │  FastAPI (app/main.py)│ │  ├─ /gmail/scan
│ │  └─ /gmail/draft      │ └─────────────┬─────────┘ │
┌─────────────▼─────────┐ │  GmailAgent (BaseAgent)│ │  ├─
fetch_emails()     │ │  ├─ analyze_email()    │ │  └─
generate_response()│ └─────────────┬─────────┘ │
┌─────────────▼─────────┐ │  OpenRouter API (gpt-oss-20b) │
└───────────────────────┘


## Key Files

| File | Purpose |
|------|---------|
| `app/agents/gmail_agent.py` | Implements `GmailAgent` (inherits
`BaseAgent`). |
| `app/services/gmail_service.py` | Handles OAuth2 and Gmail API calls. |
| `app/utils/phishing_detector.py` | Heuristic phishing detection. |
| `routers/gmail_router.py` | FastAPI endpoints for scanning and
drafting. |
| `web/pages/gmail-agent.tsx` | Next.js page with chat UI. |
| `web/components/Chatbot.tsx` | Reusable chat component. |

## OpenRouter Integration

```python
import openrouter

client = openrouter.Client(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    model="gpt-oss-20b",
)

def generate_response(prompt: str) -> str:
    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=512,
    )
    return response.choices[0].message.content

### Prompt Template

You are a professional email assistant.
The user received the following email:

{email_subject}
{email_body}

Analysis: {analysis_summary}

Draft a polite, concise reply that addresses the user’s needs and
follows best email etiquette.

## Environment Variables

# .env
GMAIL_CLIENT_ID=xxxxxxxxxxxxxxxxxxxx
GMAIL_CLIENT_SECRET=xxxxxxxxxxxxxxxxxxxx
GMAIL_REFRESH_TOKEN=xxxxxxxxxxxxxxxxxxxx
OPENROUTER_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx

## Usage

# Start the FastAPI server
uvicorn app.main:app --reload

# In the browser, navigate to /gmail-agent
# Type: "scan my latest 10 gmails"
# The UI will display each email’s analysis and a draft reply.

## Testing

• Unit – mock Gmail API and OpenRouter responses.
• Integration – test /gmail/scan endpoint with httpx.
• UI – React component tests with jest and react-testing-library.

## Future Enhancements

1. Auto-send drafted replies via Gmail API.
2. Store analysis results in a database for audit.
3. Add attachment scanning.
4. Multi-tenant support for different Gmail accounts.

---

Feel free to copy this content into a new Markdown file in the project
root.