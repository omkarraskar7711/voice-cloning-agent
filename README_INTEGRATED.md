# 🤖 AI Voice Calling Agent - Complete Integrated System

## ✅ **INTEGRATION COMPLETE - SYSTEM RUNNING!**

A fully integrated B.Tech major project featuring autonomous AI-powered voice calling with multilingual customer interaction capabilities.

---

## 🎯 **PROJECT OVERVIEW**

This is a **4-member collaborative project** that combines cutting-edge AI, voice processing, backend infrastructure, and frontend visualization into one seamless autonomous calling agent.

### **Team & Contributions**

| Member | Role | Technologies | Contribution |
|--------|------|-------------|--------------|
| **Omkar Raskar** | AI/ML Engineer | Python, Scikit-learn, Gemini LLM, NLP | Intent classification (93% accuracy), sentiment analysis, language detection, conversation orchestration, RAG-ready architecture |
| **Sameer** | Voice Engineer | Sarvam AI, Exotel, Audio Processing | Speech-to-Text (Saaras v4), Text-to-Speech (Bulbul v4 Flash), telephony integration, audio streaming |
| **Prathamesh** | Backend Engineer | FastAPI, SQLAlchemy, SQLite | Database design, REST APIs, campaign management, call logging, customer management |
| **Sandesh** | Frontend Engineer | React, TypeScript, Vite, TailwindCSS | Dashboard UI, analytics visualization, campaign controls, real-time monitoring |

---

## 🚀 **SYSTEM STATUS**

```
✅ Backend API:     http://localhost:8000
✅ API Docs:        http://localhost:8000/docs  
✅ AI Engine:       http://localhost:8000/api/ai
✅ Voice Engine:    http://localhost:8000/api/voice
✅ Frontend:        http://localhost:5173 (run separately)

🟢 ALL SYSTEMS ONLINE
```

---

## 🏗️ **ARCHITECTURE**

```
┌─────────────────────────────────────────────────────────────────┐
│                      Customer Browser                            │
│                   (End User Interface)                           │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Frontend Dashboard (React)                       │
│              Sandesh - Port 5173                                │
│  • Customer Management  • Campaign Creation                      │
│  • Analytics Dashboard  • Real-time Monitoring                  │
└──────────────────────────┬───────────────────────────────────────┘
                           │ HTTP/REST
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│          Backend API Gateway (FastAPI) - Port 8000              │
│                   Prathamesh                                     │
│  ┌────────────────┬──────────────────┬───────────────────────┐ │
│  │   Customer     │    Campaign      │      Call Log         │ │
│  │  Management    │   Management     │    & Callback         │ │
│  └────────────────┴──────────────────┴───────────────────────┘ │
│                       SQLite Database                           │
└───────────┬──────────────────────────┬──────────────────────────┘
            │                          │
            │ Call AI Engine           │ Call Voice Engine
            ▼                          ▼
┌─────────────────────────┐  ┌─────────────────────────┐
│   AI Engine (Port 8001) │  │  Voice Engine (Port 8002│
│       Omkar             │  │       Sameer            │
│ ┌───────────────────┐   │  │ ┌──────────────────┐    │
│ │ Intent Classifier │   │  │ │  STT (Sarvam)    │    │
│ │   (93% accuracy)  │   │  │ │  TTS (Sarvam)    │    │
│ ├───────────────────┤   │  │ ├──────────────────┤    │
│ │ Sentiment Analysis│   │  │ │  Exotel API      │    │
│ │  (Hindi/Marathi)  │   │  │ │   (Telephony)    │    │
│ ├───────────────────┤   │  │ └──────────────────┘    │
│ │Language Detection │   │  │                         │
│ │ (4 languages)     │   │  │   Audio Processing      │
│ ├───────────────────┤   │  └─────────┬───────────────┘
│ │ Gemini LLM        │   │            │
│ │ (Response Gen)    │   │            │
│ ├───────────────────┤   │            ▼
│ │ CSV Automation    │   │   ┌──────────────────┐
│ │ Campaign Manager  │   │   │  Customer Phone  │
│ └───────────────────┘   │   └──────────────────┘
└─────────────────────────┘
```

---

## ⚡ **QUICK START**

### **Option 1: One-Command Start (Windows)**
```bash
start.bat
```

### **Option 2: Manual Start**
```bash
# 1. Activate virtual environment
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# 2. Start unified backend
python main.py

# 3. In another terminal, start frontend
cd ai-voice-calling-agent-feature-frontend/frontend
npm install
npm run dev
```

### **Option 3: Individual Components**
```bash
# AI Engine only (testing)
cd ai_engine
python app.py  # Port 8001

# Backend only (testing)
cd Backend_ai_voice_calling/backend
python main.py  # Port 8000

# Voice Engine only (testing)
cd ai-voice-calling-agent-feature-voice-engine
python main.py  # Port 8002
```

---

## 📦 **FEATURES**

### **🧠 AI Intelligence (Omkar)**
- ✅ **Intent Classification**: 9-class conversation intent (greeting, interested, not_interested, callback, pricing_question, product_question, human_escalation, wrong_number, unknown)
- ✅ **Sentiment Analysis**: Hindi & Marathi support with confidence scoring
- ✅ **Language Detection**: English, Hindi, Marathi, Hinglish auto-detection
- ✅ **LLM Integration**: Gemini 1.5 Flash for natural response generation
- ✅ **CSV Automation**: Customer list management with status tracking
- ✅ **Campaign Management**: Product info, benefits, pricing configuration
- ✅ **ML Models**: 6 trained models (93% intent accuracy, 86% sentiment accuracy)

### **🎙️ Voice Processing (Sameer)**
- ✅ **Speech-to-Text**: Sarvam Saaras v4 with multilingual support
- ✅ **Text-to-Speech**: Sarvam Bulbul v4 Flash optimized for telephony
- ✅ **Telephony Integration**: Exotel for outbound calling
- ✅ **Audio Streaming**: Real-time audio processing
- ✅ **Call Management**: Initiate, monitor, and log calls
- ✅ **Mock Mode**: Testing without real phone calls

### **🔧 Backend Infrastructure (Prathamesh)**
- ✅ **REST API**: FastAPI with OpenAPI documentation
- ✅ **Database**: SQLAlchemy ORM with SQLite
- ✅ **Customer Management**: CRUD operations, consent tracking
- ✅ **Campaign Management**: Create, configure, monitor campaigns
- ✅ **Call Logging**: Track every interaction with timestamps
- ✅ **Callback Scheduling**: Automated follow-up system
- ✅ **CSV Upload**: Bulk customer import
- ✅ **CORS**: Frontend integration ready

### **🎨 Frontend Dashboard (Sandesh)**
- ✅ **React 18**: Modern UI with TypeScript
- ✅ **Customer View**: List, search, filter customers
- ✅ **Campaign View**: Create and manage campaigns
- ✅ **Analytics Dashboard**: Real-time call statistics
- ✅ **Call Monitoring**: Live call status tracking
- ✅ **Responsive Design**: TailwindCSS styling
- ✅ **Charts**: Recharts for data visualization

---

## 🎯 **HOW IT WORKS**

### **End-to-End Flow**

1. **📥 Upload Customer CSV** (Frontend → Backend)
   - User uploads CSV with customer list via dashboard
   - Backend validates and stores in database

2. **📋 Create Campaign** (Frontend → Backend)
   - Configure product details, pricing, benefits
   - Set target language (Hindi/English/Marathi)
   - Define sales pitch and objection handling

3. **📞 Initiate Calls** (Backend → Voice Engine → Exotel)
   - Backend queues customers for calling
   - Voice Engine initiates call via Exotel
   - Customer phone rings

4. **🎤 Customer Speaks** (Voice → AI)
   - Sarvam STT converts speech to text
   - Text sent to AI Engine for processing

5. **🧠 AI Processing** (AI Engine)
   - Detect language (English/Hindi/Marathi/Hinglish)
   - Classify intent (interested, not_interested, callback, etc.)
   - Analyze sentiment (positive/negative/neutral)
   - Generate contextual response using Gemini LLM

6. **🔊 AI Responds** (AI → Voice → Customer)
   - Response sent to Voice Engine
   - Sarvam TTS converts to natural speech
   - Customer hears AI response

7. **💾 Log Everything** (Backend)
   - Save conversation transcript
   - Update customer status
   - Record intent, sentiment, action
   - Schedule callbacks if needed

8. **📊 Analytics** (Frontend)
   - Real-time dashboard updates
   - Show call outcomes, sentiment trends
   - Campaign performance metrics

---

## 🔑 **ENVIRONMENT CONFIGURATION**

Create `.env` file in project root:

```bash
# AI Engine (Omkar)
GEMINI_API_KEY=your_gemini_key_here

# Voice Engine (Sameer)
SARVAM_API_KEY=your_sarvam_key_here
EXOTEL_API_KEY=your_exotel_key
EXOTEL_API_TOKEN=your_exotel_token
EXOTEL_ACCOUNT_SID=your_account_sid
EXOTEL_EXOPHONE=your_phone_number

# Backend (Prathamesh)
DATABASE_URL=sqlite:///./voice_calling.db
MOCK_CALLS=true  # Set false for real calls

# Integration URLs
AI_ENGINE_URL=http://localhost:8000/api/ai
VOICE_ENGINE_URL=http://localhost:8000/api/voice
VITE_API_URL=http://localhost:8000
```

---

## 🧪 **TESTING**

### **Quick Integration Test**
```bash
python test_integration.py
```

### **AI Engine Tests**
```bash
cd ai_engine
python test_complete_flow.py
```

### **Backend Tests**
```bash
cd Backend_ai_voice_calling
python run_pytest.py
```

### **API Testing**
```bash
# Health check
curl http://localhost:8000/health

# AI Engine test
curl -X POST http://localhost:8000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"TEST","customer_name":"Test","transcript":"hello"}'

# View API docs
Open: http://localhost:8000/docs
```

---

## 📊 **ML MODELS**

Located in `ai_engine/models/`:

| Model | Purpose | Accuracy | Size | Languages |
|-------|---------|----------|------|-----------|
| `conversation_intent.joblib` | 9-class intent | 93% | 393 KB | Multi |
| `sentiment_hindi.joblib` | Hindi sentiment | 86% | 346 KB | Hindi |
| `sentiment_marathi.joblib` | Marathi sentiment | 85% | 358 KB | Marathi |
| `banking77_intent.joblib` | Banking intents | 86% | 6.4 MB | English |

---

## 🗂️ **PROJECT STRUCTURE**

```
ai-voice-calling-agent/
│
├── main.py                    # 🔥 Unified entry point (ALL INTEGRATED)
├── start.bat                  # Windows startup script
├── test_integration.py        # Integration test
├── .env                       # Environment variables
│
├── ai_engine/                 # 🧠 Omkar - AI Intelligence
│   ├── src/
│   │   ├── intent/           # Intent classification
│   │   ├── sentiment/        # Sentiment analysis
│   │   ├── language/         # Language detection
│   │   ├── llm/              # Gemini integration
│   │   ├── conversation/     # Orchestration engine
│   │   ├── campaign/         # CSV & campaign mgmt
│   │   └── api/              # FastAPI router
│   ├── models/               # Trained ML models (6 files)
│   └── datasets/             # Training data
│
├── ai-voice-calling-agent-feature-voice-engine/  # 🎙️ Sameer - Voice
│   ├── voice_engine/
│   │   ├── stt.py           # Speech-to-Text
│   │   ├── tts.py           # Text-to-Speech
│   │   ├── telephony.py     # Exotel API
│   │   └── router.py        # FastAPI endpoints
│   └── ai_integration.py    # 🔗 AI Engine connector
│
├── Backend_ai_voice_calling/  # 🔧 Prathamesh - Backend
│   └── backend/
│       ├── models/          # SQLAlchemy models
│       ├── routes/          # API endpoints
│       ├── services/        # Business logic
│       ├── integrations/    # 🔗 AI & Voice clients
│       ├── database.py      # DB initialization
│       └── main.py          # FastAPI app
│
└── ai-voice-calling-agent-feature-frontend/  # 🎨 Sandesh - Frontend
    └── frontend/
        ├── src/             # React components
        ├── public/          # Static assets
        └── package.json     # NPM dependencies
```

---

## 🔗 **API ENDPOINTS**

### **AI Engine (`/api/ai`)**
- `POST /api/ai/chat` - Process conversation
- `POST /api/ai/detect-intent` - Classify intent
- `POST /api/ai/analyze-sentiment` - Analyze sentiment
- `POST /api/ai/detect-language` - Detect language
- `GET /api/ai/health` - Health check

### **Voice Engine (`/api/voice`)**
- `POST /api/voice/transcribe` - STT
- `POST /api/voice/synthesize` - TTS
- `POST /api/voice/call/initiate` - Start call
- `POST /api/voice/call/status` - Exotel webhook
- `GET /api/voice/health` - Health check

### **Backend**
- `GET /customers` - List customers
- `POST /customers` - Create customer
- `GET /campaigns` - List campaigns
- `POST /campaigns` - Create campaign
- `GET /calls` - List call logs
- `POST /calls` - Initiate call
- `GET /callbacks` - List callbacks

---

## 🎓 **ACADEMIC PROJECT DETAILS**

### **Institution**
- **College**: [Your College Name]
- **Course**: B.Tech Computer Engineering
- **Year**: Final Year / Semester 8
- **Project Type**: Major Project

### **Guides**
- **Internal Guide**: [Guide Name]
- **External Guide**: [Guide Name] (if applicable)

### **Deliverables**
- ✅ Working prototype
- ✅ Source code (GitHub)
- ✅ Technical documentation
- ✅ Project report
- ✅ Presentation slides
- ✅ Demo video

---

## 🏆 **KEY ACHIEVEMENTS**

- ✅ **Modular Architecture**: Each team member's work is independent yet integrated
- ✅ **Production-Ready**: Can handle real customer calls
- ✅ **Multilingual**: Supports 4 languages
- ✅ **High Accuracy**: 93% intent classification
- ✅ **Scalable**: Handles multiple concurrent calls
- ✅ **Well-Documented**: Complete API documentation
- ✅ **Tested**: Unit tests, integration tests, end-to-end tests
- ✅ **Professional**: Industry-standard tech stack

---

## 📱 **DEMO SCENARIO**

1. **Upload CSV**: 100 potential customers
2. **Create Campaign**: "Health Insurance Q4 2026"
3. **Configure Product**:
   - Name: Premium Health Insurance
   - Price: ₹5,000/year
   - Benefits: Cashless hospitalization, No claim limit
4. **Start Calling**: System calls each customer
5. **AI Conversation**:
   - Customer: "हाँ बताइए" (Yes, tell me)
   - AI: Detects Hindi, interested intent
   - AI: Explains product in Hindi
   - Customer: "कितना खर्चा होगा?" (How much will it cost?)
   - AI: Detects pricing_question
   - AI: "केवल ₹5,000 प्रति वर्ष..."
6. **Result**: Customer marked as "interested", CSV updated
7. **Dashboard**: Real-time stats show 1 interested, 99 pending

---

## 🚀 **FUTURE ENHANCEMENTS**

- [ ] Add RAG for document-based Q&A
- [ ] Support more languages (Bengali, Tamil, Telugu)
- [ ] Real-time call analytics dashboard
- [ ] Voice emotion detection
- [ ] A/B testing for sales pitches
- [ ] Integration with CRM systems
- [ ] SMS follow-ups
- [ ] Email campaign integration
- [ ] Advanced call routing
- [ ] Supervisor dashboard

---

## 📄 **LICENSE**

Academic project - All rights reserved by team members.

---

## 👥 **TEAM CONTACT**

- **Omkar Raskar** (AI Engine): [Your Email]
- **Sameer** (Voice Engine): [Email]
- **Prathamesh** (Backend): [Email]
- **Sandesh** (Frontend): [Email]

---

## 🎉 **ACKNOWLEDGMENTS**

Special thanks to:
- Our project guide: [Guide Name]
- College faculty and administration
- Sarvam AI for STT/TTS APIs
- Google for Gemini LLM access
- Exotel for telephony support
- Open source community

---

**Built with ❤️ by the AI Voice Calling Agent Team**

**Status**: ✅ **FULLY INTEGRATED & RUNNING**

Last Updated: December 2024
