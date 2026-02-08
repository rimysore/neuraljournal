#!/bin/bash
# NeuralJournal - Deployment Setup Script
# This script prepares your project for deployment

echo "🚀 NeuralJournal Deployment Setup"
echo "=================================="
echo ""

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Error: Please run this from the neuraljournal directory"
    exit 1
fi

echo "📦 Step 1: Placing Docker files..."

# Copy Dockerfiles
if [ -f "backend.Dockerfile" ]; then
    cp backend.Dockerfile backend/Dockerfile
    echo "✅ Backend Dockerfile placed"
else
    echo "⚠️  backend.Dockerfile not found - please download from outputs"
fi

if [ -f "frontend.Dockerfile" ]; then
    cp frontend.Dockerfile frontend/Dockerfile
    echo "✅ Frontend Dockerfile placed"
else
    echo "⚠️  frontend.Dockerfile not found - please download from outputs"
fi

# Copy .dockerignore files
if [ -f "backend.dockerignore" ]; then
    cp backend.dockerignore backend/.dockerignore
    echo "✅ Backend .dockerignore placed"
else
    echo "⚠️  backend.dockerignore not found"
fi

if [ -f "frontend.dockerignore" ]; then
    cp frontend.dockerignore frontend/.dockerignore
    echo "✅ Frontend .dockerignore placed"
else
    echo "⚠️  frontend.dockerignore not found"
fi

# Copy docker-compose
if [ -f "docker-compose.production.yml" ]; then
    cp docker-compose.production.yml docker-compose.yml
    echo "✅ docker-compose.yml placed"
else
    echo "⚠️  docker-compose.production.yml not found"
fi

echo ""
echo "📝 Step 2: Creating .gitignore..."

cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
*.egg-info/

# Database
*.db
data/
*.pickle
token.pickle
calendar_token.pickle

# Secrets
.env
credentials.json

# IDE
.vscode/
.idea/
*.swp
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Streamlit
.streamlit/
EOF

echo "✅ .gitignore created"
echo ""

echo "🔧 Step 3: Checking environment..."

# Check if .env exists
if [ -f "backend/.env" ]; then
    echo "✅ .env file exists"
else
    echo "⚠️  .env file not found in backend/"
    echo "   Creating template..."
    cat > backend/.env << 'EOF'
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
ENVIRONMENT=production
DEBUG=False
CHROMA_DB_PATH=/app/data/chroma
SQLITE_DB_PATH=/app/data/neuraljournal.db
CORS_ORIGINS=["*"]
API_HOST=0.0.0.0
API_PORT=8000
EOF
    echo "⚠️  Please edit backend/.env and add your GROQ_API_KEY"
fi

echo ""
echo "🐳 Step 4: Testing Docker setup..."

if command -v docker &> /dev/null; then
    echo "✅ Docker is installed"
    
    # Test if Docker is running
    if docker info &> /dev/null; then
        echo "✅ Docker is running"
    else
        echo "⚠️  Docker is installed but not running"
        echo "   Please start Docker Desktop"
    fi
else
    echo "⚠️  Docker is not installed"
    echo "   Download from: https://www.docker.com/products/docker-desktop"
fi

echo ""
echo "📋 Step 5: Checking Git setup..."

if command -v git &> /dev/null; then
    echo "✅ Git is installed"
    
    # Check if git repo exists
    if [ -d ".git" ]; then
        echo "✅ Git repository initialized"
    else
        echo "⚠️  Git repository not initialized"
        echo "   Run: git init"
    fi
else
    echo "⚠️  Git is not installed"
fi

echo ""
echo "✅ Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. ⚙️  Update backend/.env with your GROQ_API_KEY"
echo "2. 🐳 Test locally: docker-compose up"
echo "3. 🔍 Verify: http://localhost:8501"
echo "4. 📤 Push to GitHub:"
echo "   git add ."
echo "   git commit -m 'Initial commit'"
echo "   git remote add origin YOUR_GITHUB_REPO_URL"
echo "   git push -u origin main"
echo "5. 🚀 Deploy to Railway (see RAILWAY_DEPLOYMENT.md)"
echo ""
echo "💡 Tip: Read RAILWAY_DEPLOYMENT.md for detailed instructions"
echo ""
