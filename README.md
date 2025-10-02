# 🚀 Agentic ERP - Complete Setup & Run Commands

## **📋 Prerequisites**
- Node.js 18+ and npm
- Python 3.8+
- Docker & Docker Compose (optional)

## **🛠️ Setup Commands**

### **1. Clone & Setup Project**
```bash
git clone https://github.com/HtetPaingLinn/AgenticERP.git
cd AgenticERP
```

### **2. Backend Setup (FastAPI)**
```bash
cd apps/ai-core

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install additional dependencies (if needed)
pip install PyJWT sqlalchemy alembic psycopg2-binary pymongo motor
```

### **3. Frontend Setup (Next.js)**
```bash
cd apps/web

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_FASTAPI_URL=http://localhost:8000" > .env.local
```

## **🚀 Running the Application**

### **Method 1: Manual Start (Recommended)**

**Terminal 1 - Start Backend:**
```bash
cd apps/ai-core
# Activate venv if not already active
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Start Frontend:**
```bash
cd apps/web
npm run dev
```

### **Method 2: Docker Setup**

**Create Docker files:**

**Backend Dockerfile** (`apps/ai-core/Dockerfile`):
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile** (`apps/web/Dockerfile`):
```dockerfile
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]
```

**Root Docker Compose** (`docker-compose.yml`):
```yaml
version: '3.8'

services:
  backend:
    build: ./apps/ai-core
    ports:
      - "8000:8000"
    environment:
      - PYTHONPATH=/app
    volumes:
      - ./apps/ai-core:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ./apps/web
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_FASTAPI_URL=http://localhost:8000
    volumes:
      - ./apps/web:/app
      - /app/node_modules
    depends_on:
      - backend
    command: npm run dev

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: agentic_erp
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

**Run with Docker:**
```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f
```

## **🔗 Access URLs**

- **Frontend (Next.js)**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Interactive API**: http://localhost:8000/redoc

## **👤 Demo Login Credentials**

| Username | Password | Role | Access Level |
|----------|----------|------|-------------|
| `admin` | `admin123` | Admin | Full system access |
| `finance` | `finance123` | Finance Manager | Finance + basic modules |
| `employee` | `employee123` | Employee | Limited access |

## **📁 Project Structure**
```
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
```

## **🎯 Available Features**

### **✅ Working Modules**
- **Authentication** - JWT-based with role permissions
- **Dashboard** - Overview with KPIs and charts
- **Customer Management** - Full CRUD operations (connected to API)
- **Inventory Management** - Product catalog and stock levels
- **Sales Management** - Orders and invoicing
- **Finance Management** - Transactions and reporting
- **HR Management** - Employee management
- **Analytics** - Charts and performance metrics
- **AI Command Cockpit** - Natural language ERP operations

### **🔧 API Endpoints**
- `GET/POST/PUT/DELETE /customers/` - Customer operations
- `GET/POST/PUT/DELETE /products/` - Product operations
- `GET/POST/PUT/DELETE /sales/orders` - Sales operations
- `GET /erp/dashboard` - Dashboard summary
- `POST /auth/login` - Authentication
- `GET /auth/me` - Current user info

## **🐛 Troubleshooting**

**Backend Issues:**
```bash
# Check if server is running
curl http://localhost:8000/docs

# Restart with verbose logging
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug
```

**Frontend Issues:**
```bash
# Clear Next.js cache
rm -rf .next
npm run dev

# Check API connection
curl http://localhost:3000/api/health
```

**Docker Issues:**
```bash
# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up

# Check container logs
docker-compose logs backend
docker-compose logs frontend
```

## **🚀 Quick Start (One Command)**
```bash
# Clone and start everything
git clone https://github.com/HtetPaingLinn/AgenticERP.git && \
cd AgenticERP && \
cd apps/ai-core && python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt && \
cd ../web && npm install && \
echo "NEXT_PUBLIC_FASTAPI_URL=http://localhost:8000" > .env.local
```

Then run in two terminals:
```bash
# Terminal 1
cd apps/ai-core && venv\Scripts\activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2  
cd apps/web && npm run dev
```

Your Agentic ERP system is now running! 🎉