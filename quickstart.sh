#!/bin/bash
# NeuralJournal Quick Start Script

set -e

echo "🧠 NeuralJournal - Quick Start Script"
echo "====================================="
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Python version: $python_version"

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your GROQ_API_KEY"
    echo "   Get your free key from: https://console.groq.com"
    read -p "Press Enter when you've added your API key..."
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "🔨 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install backend dependencies
echo "📦 Installing backend dependencies..."
cd backend
pip install --quiet -r requirements.txt
cd ..

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
cd frontend
pip install --quiet -r requirements.txt
cd ..

# Create necessary directories
echo "📁 Creating data directories..."
mkdir -p backend/data/chroma
mkdir -p backend/data/uploads
mkdir -p backend/logs

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To start NeuralJournal:"
echo ""
echo "Option 1: Run with Docker (recommended)"
echo "  docker-compose up --build"
echo ""
echo "Option 2: Run manually"
echo "  # Terminal 1: Start backend"
echo "  cd backend && uvicorn app.main:app --reload"
echo ""
echo "  # Terminal 2: Start frontend"
echo "  cd frontend && streamlit run streamlit_app.py"
echo ""
echo "Then open: http://localhost:8501"
echo ""
echo "Happy journaling! 🎉"
