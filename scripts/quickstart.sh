#!/bin/bash

# Quick Start Script for AI Design Agent
# This script helps you get started quickly

set -e

echo "========================================="
echo "   AI Design Agent - Quick Start        "
echo "========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker and Docker Compose are installed"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Please edit .env and add your API keys:"
    echo "   - ANTHROPIC_API_KEY"
    echo "   - BRIA_STAGING_API_KEY"
    echo "   - BRIA_PROD_API_KEY"
    echo ""
    read -p "Press Enter after you've added your API keys to .env..."
else
    echo "✓ .env file exists"
fi

# Validate API keys
echo ""
echo "🔍 Checking API keys..."

if grep -q "your-key-here" .env; then
    echo "⚠️  WARNING: Looks like you haven't set your API keys in .env"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "✓ API keys configured"
echo ""

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo ""
echo "🚀 Starting services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🏥 Checking service health..."

# Check backend
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✓ Backend is healthy"
else
    echo "❌ Backend health check failed"
    echo "   Check logs with: docker-compose logs backend"
fi

# Check frontend
if curl -s http://localhost:3000 > /dev/null; then
    echo "✓ Frontend is healthy"
else
    echo "⚠️  Frontend may still be starting up..."
fi

echo ""
echo "========================================="
echo "   🎉 AI Design Agent is running!       "
echo "========================================="
echo ""
echo "📍 Access points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "📚 Useful commands:"
echo "   View logs:     docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart:       docker-compose restart"
echo ""
echo "🎨 Ready to create amazing designs!"
echo ""
