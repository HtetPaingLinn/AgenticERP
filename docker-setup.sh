#!/bin/bash

# Agentic ERP Docker Setup Script

set -e

echo "🚀 Agentic ERP - Docker Automated Script (HTN)"
echo "================================"
echo ""


if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker Desktop first."
    exit 1
fi

echo "✅ Docker is running"
echo ""


echo "🛑 Stopping existing containers..."
docker-compose down


# echo "🗑️  Removing old volumes..."
# docker-compose down -v


echo "🔨 Building Docker images..."
docker-compose build --no-cache


echo "🚀 Starting all services..."
docker-compose up -d


echo ""
echo "⏳ Waiting for services to start..."
sleep 10


echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📍 Access your application:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo ""
echo "📝 Useful commands:"
echo "   - View logs: docker-compose logs -f"
echo "   - Stop services: docker-compose down"
echo "   - Restart: docker-compose restart"
echo ""
echo "🔍 If services aren't working, check logs:"
echo "   docker-compose logs web"
echo "   docker-compose logs ai-core"
