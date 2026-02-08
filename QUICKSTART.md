# NeuralJournal - Quick Start Guide

Get up and running in 5 minutes! ⚡

## Prerequisites

- Python 3.11+ installed
- Git installed
- Groq API key (free from https://console.groq.com)

## Setup Steps

### 1. Get Your Groq API Key (2 minutes)

1. Go to https://console.groq.com
2. Sign up (free)
3. Create an API key
4. Copy it (you'll need it in step 3)

### 2. Clone & Setup (2 minutes)

```bash
# Clone the repository
git clone <your-repo-url>
cd neuraljournal

# Run the quick start script
./quickstart.sh

# OR manually:
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install backend dependencies
cd backend && pip install -r requirements.txt && cd ..

# Install frontend dependencies
cd frontend && pip install -r requirements.txt && cd ..
```

### 3. Configure Environment (1 minute)

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Groq API key
# Required: GROQ_API_KEY=your_key_here
```

### 4. Run NeuralJournal (1 minute)

**Option A: Docker (Recommended)**
```bash
docker-compose up --build
```

**Option B: Manual**
```bash
# Terminal 1: Backend
cd backend
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
streamlit run streamlit_app.py
```

### 5. Access the App

Open your browser to: **http://localhost:8501**

## First Steps

1. **Upload a Document**
   - Click "Browse files" in the sidebar
   - Select a PDF, TXT, MD, or DOCX file
   - Click "Process Document"

2. **Chat with Your Data**
   - Type a question in the chat box
   - Ask things like:
     - "What are the main points in this document?"
     - "Summarize the key findings"
     - "What did the document say about [topic]?"

3. **Explore Features**
   - Check memory stats in the sidebar
   - View sources for each answer
   - Upload more documents to build your knowledge base

## Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify your Groq API key in .env
- Check logs in `backend/logs/neuraljournal.log`

### Frontend shows "Backend Offline"
- Make sure backend is running first
- Check http://localhost:8000/health in your browser
- Verify BACKEND_URL in frontend code

### Document upload fails
- Check file size (max 50MB by default)
- Ensure supported format (PDF, TXT, MD, DOCX)
- Check backend logs for errors

## Next Steps

- 📖 Read full [README.md](README.md) for details
- 🔌 Connect Gmail/Calendar (Day 2 feature)
- 🤝 Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- 🐛 Report issues on GitHub

## Support

- 💬 GitHub Discussions for questions
- 🐛 GitHub Issues for bugs
- 📧 Email: your-email@example.com

---

**You're all set! Start building your AI life operating system! 🚀**
