# Quick Setup Guide 🚀

This guide will help you get the AI Voice Calling Agent running in under 10 minutes.

## Prerequisites ✅

- Python 3.10 or higher
- Git
- Node.js 18+ (for frontend)
- 5 GB free disk space

## Step 1: Clone the Repository

```bash
git clone https://github.com/omkarraskar7711/voice-cloning-agent.git
cd voice-cloning-agent
```

## Step 2: Python Environment Setup

### Windows
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-unified.txt
```

### Linux/Mac
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-unified.txt
```

## Step 3: Train the Models

The model files are gitignored due to size. Train them locally:

```bash
# This takes 2-3 minutes
python ai_engine/training/train_conversation_intent.py
```

You should see:
```
✓ Dataset created: 848 samples
✓ Model trained: 93% accuracy
✓ Saved to: ai_engine/models/conversation_intent.joblib
```

## Step 4: Configure Environment

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

**Edit `.env` file:**
```env
# Required for production (optional for development)
GEMINI_API_KEY=your_key_here
SARVAM_API_KEY=your_key_here
EXOTEL_SID=your_sid_here
EXOTEL_TOKEN=your_token_here

# Leave these as-is for development
DATABASE_URL=sqlite:///./ai_voice_calling.db
HOST=0.0.0.0
PORT=8000
DEBUG=true
```

**Note:** The system works in mock mode without API keys for development and testing.

## Step 5: Start the Server

### Windows
```bash
start.bat
```

### Linux/Mac
```bash
chmod +x start.sh
./start.sh
```

Or manually:
```bash
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     AI Engine loaded
INFO:     Voice Engine loaded
INFO:     Backend loaded
```

## Step 6: Verify Installation

Open a new terminal and test the health endpoint:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "components": {
    "backend": "online",
    "ai_engine": "online",
    "voice_engine": "online"
  }
}
```

## Step 7: Test Intent Detection

```bash
curl -X POST http://localhost:8000/api/ai/detect-intent \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"I want to know the price\",\"language\":\"english\"}"
```

Expected response:
```json
{
  "intent": "pricing_question",
  "confidence": 0.92
}
```

## Step 8: Start Frontend (Optional)

In a new terminal:

```bash
cd ai-voice-calling-agent-feature-frontend/frontend
npm install
npm run dev
```

Frontend will be available at: `http://localhost:5173`

## 🎯 Quick Test Flow

### Test 1: Intent Detection
```bash
curl -X POST http://localhost:8000/api/ai/detect-intent \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"Hello, how are you?\",\"language\":\"english\"}"
```

### Test 2: Language Detection
```bash
curl -X POST http://localhost:8000/api/ai/detect-language \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"नमस्ते, मैं रुचि रखता हूं\"}"
```

### Test 3: Full Chat
```bash
curl -X POST http://localhost:8000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"I am interested in your product\",\"session_id\":\"test123\"}"
```

### Test 4: Upload Customer CSV
Create `test_customers.csv`:
```csv
phone,name,language,status,call_attempts,last_response
9876543210,Test User,english,pending,0,
```

Upload:
```bash
curl -X POST http://localhost:8000/api/ai/campaign/upload \
  -F "file=@test_customers.csv"
```

## 🔧 Troubleshooting

### Issue: Import Error
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
pip install -r requirements-unified.txt
```

### Issue: Model Not Found
```
FileNotFoundError: [Errno 2] No such file: 'ai_engine/models/conversation_intent.joblib'
```

**Solution:**
```bash
python ai_engine/training/train_conversation_intent.py
```

### Issue: Port Already in Use
```
OSError: [Errno 98] Address already in use
```

**Solution:**
```bash
# Edit .env and change port
PORT=8001
```

Or kill the process:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Issue: Frontend Won't Start
```
npm ERR! Cannot find module
```

**Solution:**
```bash
cd ai-voice-calling-agent-feature-frontend/frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

## 📊 What Should Work Now

After completing setup, you should be able to:

✅ Start unified server at port 8000  
✅ Check health endpoint  
✅ Detect intents in English/Hindi/Marathi  
✅ Detect language automatically  
✅ Analyze sentiment  
✅ Process chat messages  
✅ Upload customer CSV files  
✅ View API documentation at http://localhost:8000/docs  

## 🎨 Frontend Features (if started)

- Dashboard with KPIs
- Real-time call monitoring
- Campaign management
- Call logs and transcripts
- Analytics and charts

## 🔑 API Keys (Optional for Development)

You can get API keys from:

1. **Gemini API**: https://makersuite.google.com/app/apikey
2. **Sarvam AI**: https://www.sarvam.ai/
3. **Exotel**: https://exotel.com/

The system works in mock mode without keys for development.

## 📝 Development Mode

For development without real API calls:

1. Leave API keys empty in `.env`
2. System will use mock LLM responses
3. All ML models work locally
4. Perfect for testing and demos

## 🚀 Production Deployment

For production deployment:

1. Add all API keys in `.env`
2. Set `DEBUG=false`
3. Use PostgreSQL instead of SQLite
4. Set up proper logging
5. Configure CORS for frontend domain
6. Use gunicorn/uvicorn with multiple workers

## 📞 Support

If you encounter issues:

1. Check [INTEGRATION_STATUS.md](INTEGRATION_STATUS.md)
2. Read [README_INTEGRATED.md](README_INTEGRATED.md)
3. Open an issue on GitHub
4. Contact team members

## ⏱️ Expected Setup Time

- Steps 1-3: 5 minutes
- Steps 4-5: 2 minutes
- Steps 6-7: 1 minute
- Step 8 (optional): 3 minutes

**Total: 8-11 minutes**

## 🎓 For Team Members

### Omkar (AI Engine)
Focus on:
- AI Engine endpoints
- Model training and optimization
- Intent/Sentiment accuracy improvements

### Sameer (Voice Engine)
Focus on:
- Voice Engine endpoints
- STT/TTS integration
- Exotel telephony

### Sandesh (Frontend)
Focus on:
- Frontend at port 5173
- Dashboard components
- API integration

### Backend Team Member
Focus on:
- Backend endpoints
- Database models
- Campaign logic

## 📚 Next Steps

After setup:

1. Read [README.md](README.md) for complete documentation
2. Explore API at http://localhost:8000/docs
3. Run integration tests: `python test_integration.py`
4. Test all endpoints
5. Connect frontend to backend
6. Add real API keys for production

---

Happy Coding! 🎉
