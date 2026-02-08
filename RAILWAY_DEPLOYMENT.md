# 🚀 NeuralJournal - Railway Deployment Guide

## 🎯 Overview
Deploy NeuralJournal to Railway.app in ~30 minutes!

Railway is the EASIEST deployment platform:
- ✅ Free $5 credit/month
- ✅ Auto-deploys from GitHub
- ✅ Built-in PostgreSQL, Redis (if needed)
- ✅ Custom domains
- ✅ Auto SSL certificates
- ✅ Simple pricing

---

## 📋 PREREQUISITES

Before starting, make sure you have:
- [x] GitHub account
- [x] Railway account (create at railway.app)
- [x] Groq API key
- [x] Git installed on your computer
- [x] All Docker files from outputs folder

---

## 🚀 STEP-BY-STEP DEPLOYMENT

### **PHASE 1: Prepare Files** (10 min)

#### 1.1 Place Docker Files

```bash
cd /Users/rithvikms/Documents/neuraljournal

# Copy Dockerfiles
cp ~/Downloads/backend.Dockerfile backend/Dockerfile
cp ~/Downloads/frontend.Dockerfile frontend/Dockerfile

# Copy .dockerignore files
cp ~/Downloads/backend.dockerignore backend/.dockerignore
cp ~/Downloads/frontend.dockerignore frontend/.dockerignore

# Copy docker-compose
cp ~/Downloads/docker-compose.production.yml docker-compose.yml
```

#### 1.2 Update .env File

Edit `backend/.env` to add production settings:

```env
# Groq API
GROQ_API_KEY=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
GROQ_MODEL=llama-3.3-70b-versatile

# Environment
ENVIRONMENT=production
DEBUG=False

# Database paths
CHROMA_DB_PATH=/app/data/chroma
SQLITE_DB_PATH=/app/data/neuraljournal.db

# CORS (Railway will provide the URL)
CORS_ORIGINS=["*"]

# Host
API_HOST=0.0.0.0
API_PORT=8000
```

#### 1.3 Create .gitignore (if not exists)

```bash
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

# Database
*.db
data/
*.pickle

# Secrets
.env
credentials.json

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/
EOF
```

---

### **PHASE 2: Push to GitHub** (10 min)

#### 2.1 Initialize Git (if not done)

```bash
cd /Users/rithvikms/Documents/neuraljournal

# Initialize repo
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - NeuralJournal v1.0"
```

#### 2.2 Create GitHub Repository

1. Go to https://github.com
2. Click "+" → "New repository"
3. Name it: `neuraljournal`
4. Description: "AI Life Operating System - Personal AI Companion"
5. Make it **Public** (for Railway free tier)
6. Click "Create repository"

#### 2.3 Push to GitHub

```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/neuraljournal.git

# Push
git branch -M main
git push -u origin main
```

**Replace `YOUR_USERNAME` with your GitHub username!**

---

### **PHASE 3: Deploy to Railway** (15 min)

#### 3.1 Create Railway Account

1. Go to https://railway.app
2. Click "Start a New Project"
3. Sign in with GitHub
4. Authorize Railway to access your repos

#### 3.2 Deploy Backend

1. Click "**New Project**"
2. Select "**Deploy from GitHub repo**"
3. Select your `neuraljournal` repo
4. Railway will detect the project

**Configure Backend Service:**

5. Click "**Add Service**" → "**GitHub Repo**"
6. Select root directory (it will find backend/Dockerfile)
7. Click on the service → "**Settings**"
8. Set **Root Directory**: `backend`
9. Set **Dockerfile Path**: `backend/Dockerfile`

**Add Environment Variables:**

10. Click "**Variables**" tab
11. Add these variables:

```
GROQ_API_KEY = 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
GROQ_MODEL = llama-3.3-70b-versatile
ENVIRONMENT = production
DEBUG = False
```

12. Click "**Deploy**"

#### 3.3 Get Backend URL

1. Wait for deployment to complete (~2-3 min)
2. Click "**Settings**" → "**Networking**"
3. Click "**Generate Domain**"
4. Copy the URL (something like: `neuraljournal-backend.up.railway.app`)

#### 3.4 Deploy Frontend

1. In same project, click "**New Service**"
2. Select "**GitHub Repo**" → same repo
3. Click service → "**Settings**"
4. Set **Root Directory**: `frontend`
5. Set **Dockerfile Path**: `frontend/Dockerfile`

**Add Environment Variable:**

6. Click "**Variables**" tab
7. Add:

```
BACKEND_URL = https://YOUR-BACKEND-URL.up.railway.app
```

**Replace with your actual backend URL from step 3.3!**

8. Click "**Deploy**"

#### 3.5 Get Frontend URL

1. Wait for deployment (~2-3 min)
2. Click "**Settings**" → "**Networking**"  
3. Click "**Generate Domain**"
4. Copy the URL (something like: `neuraljournal.up.railway.app`)

**THIS IS YOUR LIVE APP URL! 🎉**

---

### **PHASE 4: Test Your Live App!** (10 min)

#### 4.1 Open Your App

Visit: `https://YOUR-FRONTEND-URL.up.railway.app`

You should see NeuralJournal loading!

#### 4.2 Test All Features

- [ ] Upload a document
- [ ] Chat with AI
- [ ] Generate morning briefing
- [ ] Check document management
- [ ] Export chat
- [ ] Toggle theme
- [ ] Check settings

#### 4.3 Check Backend Health

Visit: `https://YOUR-BACKEND-URL.up.railway.app/health`

Should return: `{"status": "healthy"}`

#### 4.4 Check API Docs

Visit: `https://YOUR-BACKEND-URL.up.railway.app/docs`

Should show FastAPI docs interface!

---

## ✅ SUCCESS CHECKLIST

After deployment, verify:

- [ ] Frontend loads without errors
- [ ] Backend health check returns OK
- [ ] Can upload documents
- [ ] Chat works properly
- [ ] Source citations appear
- [ ] Morning briefing generates
- [ ] Theme toggle works
- [ ] Settings page accessible
- [ ] No CORS errors in console

---

## 🐛 TROUBLESHOOTING

### Frontend can't connect to backend

**Problem:** CORS errors in browser console

**Solution:**
1. Check BACKEND_URL in frontend environment variables
2. Make sure it's `https://` not `http://`
3. Verify backend is actually running

### Backend fails to start

**Problem:** Build fails or crashes on startup

**Solution:**
1. Check Railway logs: Click service → "Deployments" → "View Logs"
2. Common issues:
   - Missing GROQ_API_KEY
   - Wrong Python version
   - Missing dependencies

**Fix:** Update environment variables and redeploy

### Database not persisting

**Problem:** Data disappears on restart

**Solution:**
Railway has ephemeral file systems. Add a volume:

1. Click backend service → "Data" → "Add Volume"
2. Mount path: `/app/data`
3. Redeploy

### Out of Railway credits

**Problem:** App stops working mid-month

**Solution:**
- Free tier: $5/month credit
- Usage: ~$3-4/month for this app
- Upgrade plan if needed

---

## 💰 COST ESTIMATE

**Railway Pricing:**
- Free tier: $5 credit/month
- Each service: ~$1-2/month
- Total: ~$3-4/month (fits in free tier!)

**If you exceed:**
- Hobby plan: $5/month
- Pro plan: $20/month

**You'll likely stay within free tier! 🎉**

---

## 🚀 OPTIONAL: Custom Domain

Want `neuraljournal.com` instead of `railway.app`?

1. Buy domain (Namecheap, GoDaddy)
2. Railway → Service → Settings → Custom Domain
3. Add your domain
4. Update DNS records (Railway shows you how)
5. Wait for SSL (~10 min)
6. Done!

---

## 📊 MONITORING

**Check your app health:**
1. Railway Dashboard → Your Project
2. See metrics: CPU, Memory, Network
3. View logs in real-time
4. Set up alerts (optional)

**Logs:**
- Click service → "Deployments" → "View Logs"
- See all console output
- Debug issues in real-time

---

## 🔄 UPDATES & REDEPLOYMENT

**To update your app:**

```bash
# Make changes locally
git add .
git commit -m "Update: Added new feature"
git push origin main
```

**Railway auto-deploys on push!** 🎉

No manual redeployment needed!

---

## ⚠️ IMPORTANT NOTES

1. **Environment Variables:**
   - Never commit .env to GitHub
   - Always set them in Railway dashboard
   - Groq API key should be in Railway, not code

2. **Database:**
   - SQLite and ChromaDB data stored in `/app/data`
   - Add volume for persistence
   - Backup important data regularly

3. **Costs:**
   - Monitor Railway usage
   - Free tier usually sufficient
   - Set up billing alerts

4. **Security:**
   - Railway provides HTTPS automatically
   - Update CORS origins to your domain
   - Don't expose sensitive endpoints

---

## 🎉 CONGRATULATIONS!

You've deployed NeuralJournal to the internet!

**Share your app:**
- Give URL to friends/colleagues
- Post on social media
- Add to your portfolio
- Get feedback!

**What's next:**
- Monitor usage
- Add Gmail/Calendar
- Add more features
- Scale as needed

**YOUR APP IS LIVE! 🚀**

---

## 📝 DEPLOYMENT SUMMARY

**Your URLs:**
- Frontend: `https://neuraljournal.up.railway.app`
- Backend: `https://neuraljournal-backend.up.railway.app`
- API Docs: `https://neuraljournal-backend.up.railway.app/docs`

**Time to deploy:** ~30-45 minutes
**Cost:** $0-5/month (free tier)
**Maintenance:** Auto-deploys on git push

**YOU DID IT! 🎊**
