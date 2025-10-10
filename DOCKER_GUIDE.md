# Docker Setup Guide for Agentic ERP

## Prerequisites
- Docker Desktop installed and running
- Docker Compose v3.9 or higher

## Services Overview
- **postgres**: PostgreSQL database (Port 5432)
- **mongo**: MongoDB database (Port 27017)
- **ai-core**: FastAPI backend (Port 8000)
- **web**: Next.js frontend (Port 3000)

## Quick Start

### 1. First Time Setup

```bash
# Make sure you're in the project root directory
cd /path/to/AgenticERP

# Build and start all services
docker-compose up --build

# Working command to run docker container (9 October 2025)
docker-compose up --build -d
```

### 2. Subsequent Runs

```bash
# Start all services (without rebuilding)
docker-compose up

# Or run in detached mode (background)
docker-compose up -d
```

### 3. Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears all data)
docker-compose down -v
```

## Troubleshooting

### Issue: Containers not starting
**Solution:**
```bash
# Check logs for specific service
docker-compose logs web
docker-compose logs ai-core
docker-compose logs postgres
docker-compose logs mongo

# Rebuild specific service
docker-compose up --build web
```

### Issue: Port already in use
**Solution:**
```bash
# Check what's using the port (macOS/Linux)
lsof -i :3000
lsof -i :8000

# Kill the process or change port in docker-compose.yml
```

### Issue: Database connection errors
**Solution:**
```bash
# Restart just the database services
docker-compose restart postgres mongo

# Check database logs
docker-compose logs postgres
```

### Issue: Changes not reflecting
**Solution:**
```bash
# Rebuild without cache
docker-compose build --no-cache
docker-compose up
```

## Accessing Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432
- **MongoDB**: localhost:27017

## Development Tips

### View Real-time Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f web
```

### Execute Commands in Container
```bash
# Access web container shell
docker-compose exec web sh

# Access ai-core container shell
docker-compose exec ai-core bash

# Run migrations in ai-core
docker-compose exec ai-core alembic upgrade head
```

### Rebuild Single Service
```bash
docker-compose up -d --build web
```

## Environment Variables

The docker-compose.yml includes default environment variables. For custom configuration:

1. Create `.env` file in project root:
```bash
# Database
POSTGRES_USER=erp_user
POSTGRES_PASSWORD=your_password
POSTGRES_DB=erpdb

# API Keys
OPENROUTER_API_KEY=your_key_here
```

2. Reference in docker-compose.yml using `${VARIABLE_NAME}`

## Clean Up

### Remove all containers and images
```bash
# Stop and remove containers
docker-compose down

# Remove unused images
docker image prune -a

# Remove all volumes (WARNING: deletes all data)
docker-compose down -v
```

## Common Commands Cheat Sheet

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild services
docker-compose up --build

# Check running containers
docker-compose ps

# Restart a service
docker-compose restart web

# Remove and recreate containers
docker-compose up -d --force-recreate
```
