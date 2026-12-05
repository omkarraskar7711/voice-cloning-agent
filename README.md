# AI Voice Calling Agent 🤖📞

An intelligent, autonomous AI voice calling agent that makes outbound calls to customers, conducts multilingual conversations, detects intent and sentiment, and updates campaign results in real-time.

## 🌟 Features

- **Multilingual Support**: Conversations in English, Hindi, Marathi, and Hinglish
- **Intent Detection**: 93% accuracy with 9 conversation intents (greeting, interested, not_interested, callback, pricing_question, product_question, human_escalation, wrong_number, unknown)
- **Sentiment Analysis**: Real-time emotion detection for Hindi and Marathi
- **Voice Engine**: STT/TTS using Sarvam AI, telephony via Exotel
- **Campaign Management**: CSV-based customer automation with status tracking
- **Professional Dashboard**: React frontend with real-time analytics and monitoring
- **Complete Integration**: All 4 components working together seamlessly

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Unified Server (Port 8000)               │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  AI Engine   │  │ Voice Engine │  │   Backend    │      │
│  │              │  │              │  │              │      │
│  │ - Intent     │  │ - STT/TTS    │  │ - Campaigns  │      │
│  │ - Sentiment  │  │ - Telephony  │  │ - Customers  │      │
│  │ - Language   │  │ - Audio      │  │ - Call Logs  │      │
│  │ - LLM        │  │              │  │ - Callbacks  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              ↕
                    ┌──────────────────┐
                    │  React Frontend  │
                    │   (Port 5173)    │
                    │                  │
                    │ - Dashboard      │
                    │ - Analytics      │
                    │ - Live Monitor   │
                    │ - Call Logs      │
                    └──────────────────┘
```

## 📦 Components

### 1. AI Engine
Located in `ai_engine/`

**Models:**
- **Conversation Intent Classifier**: 93% accuracy, 9 classes
- **Sentiment Analyzers**: Hindi and Marathi emotion detection
- **Banking77 Intent**: 86% accuracy for customer support queries

**Services:**
- Language Detection (script-based)
- LLM Integration (Gemini with mock fallback)
- Campaign Management
- CSV Handler

**Key Files:**
```
ai_engine/
├── models/                    # Trained ML models (.joblib)
├── src/
│   ├── intent/               # Intent classification
│   ├── sentiment/            # Sentiment analysis
│   ├── language/             # Language detection
│   ├── llm/                  # LLM providers
│   ├── conversation/         # Conversation engine
│   ├── campaign/             # Campaign & CSV handling
│   └── api/                  # FastAPI routes
├── training/                  # Model training scripts
├── datasets/                  # Training data
└── app.py                    # Standalone AI Engine server
```

### 2. Voice Engine
Located in `ai-voice-calling-agent-feature-voice-engine/`

**Features:**
- Speech-to-Text (Sarvam AI)
- Text-to-Speech (Sarvam AI)
- Exotel telephony integration
- Audio processing
- Real-time conversation handling

**Key Files:**
```
voice_engine/
├── stt.py                    # Speech-to-Text
├── tts.py                    # Text-to-Speech
├── telephony.py              # Exotel integration
├── conversation.py           # Conversation flow
├── audio_processor.py        # Audio handling
└── router.py                 # FastAPI routes
```

### 3. Backend
Located in `Backend_ai_voice_calling/backend/`

**Features:**
- Campaign management
- Customer database
- Call logging
- Callback scheduling
- Queue runner for automated calls

**Database Models:**
- Campaigns
- Customers
- Call Logs
- Callbacks

**Key Files:**
```
backend/
├── models/                   # SQLAlchemy models
├── routes/                   # API endpoints
├── services/                 # Business logic
├── schemas/                  # Pydantic schemas
├── integrations/             # AI & Voice clients
└── main.py                   # Backend server
```

### 4. Frontend
Located in `ai-voice-calling-agent-feature-frontend/frontend/`

**Pages:**
- Overview Dashboard (KPIs, analytics)
- Live Monitor (real-time calls)
- Call Logs (history, transcripts)
- Agent Status
- Analytics
- Settings

**Tech Stack:**
- React + TypeScript
- Vite
- TailwindCSS
- Chart.js for visualizations

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+ (for frontend)
- Git

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/omkarraskar7711/voice-cloning-agent.git
cd voice-cloning-agent
```

2. **Set up Python virtual environment:**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

3. **Install Python dependencies:**
```bash
pip install -r requirements-unified.txt
```

4. **Configure environment variables:**
```bash
# Copy the example file
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Edit .env and add your API keys:
# - GEMINI_API_KEY (for LLM)
# - SARVAM_API_KEY (for STT/TTS)
# - EXOTEL_SID, EXOTEL_TOKEN (for telephony)
```

5. **Start the unified server:**
```bash
python main.py
```

The server will start at `http://localhost:8000`

6. **Start the frontend** (in a new terminal):
```bash
cd ai-voice-calling-agent-feature-frontend/frontend
npm install
npm run dev
```

Frontend will be at `http://localhost:5173`

## 📊 Trained Models

All models are in `ai_engine/models/`:

| Model | Accuracy | Classes | Size | Purpose |
|-------|----------|---------|------|---------|
| `conversation_intent.joblib` | 93% | 9 | 393KB | Main conversation intent |
| `sentiment_hindi.joblib` | - | 3 | 346KB | Hindi sentiment |
| `sentiment_marathi.joblib` | - | 3 | 358KB | Marathi sentiment |
| `banking77_intent.joblib` | 86% | 77 | 6.4MB | Banking customer support |

**Note:** Large model files (`.joblib`) are gitignored. You need to train them locally:

```bash
# Train conversation intent model
.venv\Scripts\python.exe ai_engine\training\train_conversation_intent.py

# Train sentiment models
.venv\Scripts\python.exe ai_engine\training\train_sentiment.py
```

## 🔌 API Endpoints

### Health Check
```bash
GET /health
```

### AI Engine
```bash
POST /api/ai/detect-intent          # Detect conversation intent
POST /api/ai/detect-sentiment       # Analyze sentiment
POST /api/ai/detect-language        # Detect language
POST /api/ai/chat                   # Full conversation processing
POST /api/ai/campaign/upload        # Upload customer CSV
GET  /api/ai/campaign/{id}          # Get campaign status
POST /api/ai/campaign/{id}/start    # Start campaign
```

### Voice Engine
```bash
POST /api/voice/make-call           # Initiate outbound call
POST /api/voice/process-audio       # Process audio input
POST /api/voice/synthesize          # Text-to-speech
```

### Backend
```bash
# Campaigns
GET    /api/campaigns               # List campaigns
POST   /api/campaigns               # Create campaign
GET    /api/campaigns/{id}          # Get campaign
PUT    /api/campaigns/{id}          # Update campaign
DELETE /api/campaigns/{id}          # Delete campaign

# Customers
GET    /api/customers               # List customers
POST   /api/customers               # Add customer
GET    /api/customers/{id}          # Get customer
PUT    /api/customers/{id}          # Update customer

# Call Logs
GET    /api/calls                   # List calls
GET    /api/calls/{id}              # Get call details

# Callbacks
GET    /api/callbacks               # List callbacks
POST   /api/callbacks               # Schedule callback
```

## 📝 Testing

### Test AI Services
```bash
python ai_engine/test_services.py
```

### Test Integration
```bash
python test_integration.py
```

### Test API Endpoints
```bash
# Health check
curl http://localhost:8000/health

# Intent detection
curl -X POST http://localhost:8000/api/ai/detect-intent \
  -H "Content-Type: application/json" \
  -d "{\"text\":\"I want to know the price\",\"language\":\"english\"}"

# Chat
curl -X POST http://localhost:8000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Hello, I am interested\",\"session_id\":\"test123\"}"
```

## 📂 CSV Campaign Format

Create a CSV file with customer data:

```csv
phone,name,language,status,call_attempts,last_response
9876543210,Rahul Sharma,hindi,pending,0,
9876543211,Priya Patel,english,pending,0,
8765432109,Amit Kumar,marathi,pending,0,
```

Upload via API:
```bash
curl -X POST http://localhost:8000/api/ai/campaign/upload \
  -F "file=@customers.csv"
```

## 🎯 Intent Classes

The conversation intent model detects:

1. **greeting** - Initial greetings
2. **interested** - Customer shows interest
3. **not_interested** - Customer declines
4. **callback** - Requests callback later
5. **pricing_question** - Asks about pricing
6. **product_question** - Product inquiries
7. **human_escalation** - Wants to talk to human
8. **wrong_number** - Wrong person/number
9. **unknown** - Unrecognized intent

## 📈 Model Training

### Train Conversation Intent Model

```bash
# Generate synthetic training data
python ai_engine/datasets/create_conversation_intent_data.py

# Train the model
python ai_engine/training/train_conversation_intent.py
```

This creates 848 samples (train/val/test) with 9 intent classes and achieves 93% accuracy using TF-IDF + Logistic Regression.

### Train Sentiment Models

```bash
python ai_engine/training/train_sentiment.py
```

## 🔧 Configuration

Main configuration in `.env`:

```env
# LLM
GEMINI_API_KEY=your_gemini_api_key

# Voice
SARVAM_API_KEY=your_sarvam_api_key

# Telephony
EXOTEL_SID=your_exotel_sid
EXOTEL_TOKEN=your_exotel_token
EXOTEL_PHONE=your_exotel_phone

# Database
DATABASE_URL=sqlite:///./ai_voice_calling.db

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true
```

## 🛠️ Development

### Project Structure
```
voice-cloning-agent/
├── ai_engine/                    # AI Engine component
├── ai-voice-calling-agent-feature-voice-engine/  # Voice Engine
├── Backend_ai_voice_calling/     # Backend component
├── ai-voice-calling-agent-feature-frontend/      # Frontend
├── main.py                       # Unified server entry point
├── test_integration.py           # Integration tests
├── requirements-unified.txt      # Python dependencies
├── .env.example                  # Environment template
├── start.bat                     # Windows startup script
└── start.sh                      # Linux/Mac startup script
```

### Running Individual Components

**AI Engine only:**
```bash
python ai_engine/app.py  # Port 8001
```

**Backend only:**
```bash
cd Backend_ai_voice_calling/backend
python main.py  # Port 8000
```

**Voice Engine only:**
```bash
cd ai-voice-calling-agent-feature-voice-engine
python main.py  # Port 8002
```

## 🤝 Team

This project is developed by a 4-member B.Tech team:
- **Omkar Raskar** - AI Engine, Integration
- **Sameer** - Voice Engine (STT/TTS/Telephony)
- **Sandesh** - Frontend (React Dashboard)
- **[Team Member 4]** - Backend (FastAPI/Database)

## 📄 Documentation

Detailed documentation:
- [Integration Status](INTEGRATION_STATUS.md) - Current integration status
- [Integration Guide](README_INTEGRATED.md) - Complete integration documentation

## 🐛 Troubleshooting

### Common Issues

**1. Import errors:**
```bash
# Reinstall dependencies
pip install -r requirements-unified.txt
```

**2. Model files missing:**
```bash
# Train models locally
python ai_engine/training/train_conversation_intent.py
python ai_engine/training/train_sentiment.py
```

**3. Port already in use:**
```bash
# Change port in .env
PORT=8001
```

**4. API keys not working:**
- Verify keys in `.env` file
- System works in mock mode without keys for development

## 📜 License

This project is developed for educational purposes as part of B.Tech final year project.

## 🔗 Links

- **Repository**: https://github.com/omkarraskar7711/voice-cloning-agent
- **Issues**: https://github.com/omkarraskar7711/voice-cloning-agent/issues

## 🎓 Academic Context

**Project Title**: AI Voice Calling Agent  
**Institution**: [Your Institution]  
**Course**: B.Tech Computer Engineering  
**Semester**: 5  
**Academic Year**: 2024-25

## ⭐ Key Achievements

- ✅ 93% intent classification accuracy
- ✅ Multilingual support (4 languages)
- ✅ All 4 components integrated
- ✅ Real-time conversation processing
- ✅ Professional dashboard UI
- ✅ CSV-based automation
- ✅ Complete API documentation
- ✅ Comprehensive testing suite

---

Built with ❤️ by the AI Voice Calling Agent Team
