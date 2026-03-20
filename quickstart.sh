#!/bin/bash
# Quick start setup script for LMS API

echo "🚀 LMS API Quick Start Setup"
echo "=============================="

# Check Python version
echo "✓ Checking Python version..."
python3 --version

# Create virtual environment
echo "✓ Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
echo "✓ Installing dependencies..."
pip install -r requirements.txt

# Create .env file
echo "✓ Creating .env file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "  ⚠️  Update .env with your database credentials"
else
    echo "  ℹ️  .env already exists"
fi

# Start PostgreSQL with Docker (optional)
echo ""
read -p "Would you like to start PostgreSQL with Docker Compose? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "✓ Starting Docker containers..."
    docker-compose up -d
    echo "  ✓ PostgreSQL is starting at localhost:5432"
    sleep 3
fi

# Run the API
echo ""
echo "✓ Starting LMS API..."
echo "📝 API Documentation: http://localhost:8000/docs"
echo "🔍 ReDoc: http://localhost:8000/redoc"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
