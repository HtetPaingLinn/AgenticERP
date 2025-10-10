AgenticERP/
├── apps/
│   ├── ai-core/          # FastAPI Backend
│   │   ├── app/
│   │   │   ├── main.py   # FastAPI app
│   │   │   ├── routers/  # API endpoints
│   │   │   ├── models/   # Data models
│   │   │   └── data/     # Mock data
│   │   └── requirements.txt
│   └── web/              # Next.js Frontend
│       ├── src/
│       │   ├── app/      # Pages (App Router)
│       │   ├── components/ # React components
│       │   ├── contexts/ # Auth context
│       │   └── services/ # API services
│       └── package.json
├── docker-compose.yml
└── README.md