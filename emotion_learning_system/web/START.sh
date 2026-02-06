#!/bin/bash
# MERN Stack Quick Start Script
# This script starts all services needed for the emotion learning system

echo "🚀 Emotion-Aware Adaptive Learning System - MERN Stack"
echo "========================================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install from https://nodejs.org"
    exit 1
fi

if ! command -v mongod &> /dev/null; then
    echo "⚠️  MongoDB is not found in PATH. Make sure it's installed."
    echo "   Download from https://www.mongodb.com/try/download/community"
fi

echo "✅ Node.js version: $(node -v)"
echo ""

# Start services
echo "🔧 Starting services..."
echo ""

# Function to handle Ctrl+C
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    exit 0
}

trap cleanup SIGINT

# 1. MongoDB
echo -e "${BLUE}1️⃣  Starting MongoDB...${NC}"
echo "   Command: mongod"
echo "   Keep this terminal running!"
echo ""
read -p "Press Enter after MongoDB is running (in another terminal)..."

# 2. Backend
echo ""
echo -e "${BLUE}2️⃣  Starting Backend (Express + Node.js)...${NC}"
cd backend
echo "   Port: 5000"
echo "   Start with: npm run dev"
echo ""
read -p "Press Enter after backend is running (in another terminal)..."

# 3. Frontend
echo ""
echo -e "${BLUE}3️⃣  Starting Frontend (React)...${NC}"
cd ../frontend
echo "   Port: 3000"
echo "   Start with: npm start"
echo ""
read -p "Press Enter after frontend is running (in another terminal)..."

# 4. Python ML API
echo ""
echo -e "${BLUE}4️⃣  Starting Python ML API...${NC}"
echo "   Port: 8000"
echo "   Start with: python -m uvicorn src.api:app --reload"
echo ""
read -p "Press Enter after ML API is running (in another terminal)..."

echo ""
echo -e "${GREEN}✅ All services are running!${NC}"
echo ""
echo "📱 Open browser to: http://localhost:3000"
echo ""
echo "🔗 API Endpoints:"
echo "   Backend:  http://localhost:5000"
echo "   Frontend: http://localhost:3000"
echo "   ML API:   http://localhost:8000"
echo ""
echo "Ctrl+C to stop services"

# Keep script running
wait
