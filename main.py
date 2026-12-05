"""
AI Voice Calling Agent - Unified Application
Complete integration of all team components.

Team:
- Omkar: AI Engine (Intent, Sentiment, LLM, Conversation)
- Sameer: Voice Engine (STT, TTS, Exotel)
- Prathamesh: Backend (Database, Campaigns, Customers)
- Sandesh: Frontend (React Dashboard)

Run:
    python main.py

Then access:
    Backend API: http://localhost:8000
    API Docs: http://localhost:8000/docs
    Frontend: http://localhost:5173 (run separately)
"""

import sys
import logging
import asyncio
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s"
)
logger = logging.getLogger(__name__)

# Add paths
sys.path.insert(0, str(Path(__file__).parent / "Backend_ai_voice_calling" / "backend"))
sys.path.insert(0, str(Path(__file__).parent / "ai_engine"))
sys.path.insert(0, str(Path(__file__).parent / "ai-voice-calling-agent-feature-voice-engine"))

try:
    from fastapi import FastAPI, Request
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse, HTMLResponse
    from contextlib import asynccontextmanager
except ImportError:
    logger.error("FastAPI not installed in root venv. Using backend venv...")
    sys.exit(1)


# Import backend components
try:
    from Backend_ai_voice_calling.backend.database import init_db
    from Backend_ai_voice_calling.backend.routes.customers import router as customers_router
    from Backend_ai_voice_calling.backend.routes.campaigns import router as campaigns_router
    from Backend_ai_voice_calling.backend.routes.calls import router as calls_router
    from Backend_ai_voice_calling.backend.routes.callbacks import router as callbacks_router
except ImportError as e:
    logger.error(f"Backend imports failed: {e}")
    customers_router = campaigns_router = calls_router = callbacks_router = None

# Import AI Engine
try:
    sys.path.insert(0, str(Path(__file__).parent / "ai_engine"))
    from ai_engine.src.api.router import ai_router
except ImportError as e:
    logger.error(f"AI Engine import failed: {e}")
    ai_router = None

# Import Voice Engine
try:
    from voice_engine.router import voice_router
except ImportError as e:
    logger.error(f"Voice Engine import failed: {e}")
    voice_router = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and services on startup."""
    logger.info("="*70)
    logger.info("🚀 AI VOICE CALLING AGENT - STARTING UP")
    logger.info("="*70)
    
    # Initialize database
    try:
        logger.info("📦 Initializing database...")
        init_db()
        logger.info("✅ Database ready")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    # Check AI Engine
    if ai_router:
        logger.info("✅ AI Engine loaded (Intent, Sentiment, LLM)")
    else:
        logger.warning("⚠️  AI Engine not loaded")
    
    # Check Voice Engine
    if voice_router:
        logger.info("✅ Voice Engine loaded (STT, TTS, Telephony)")
    else:
        logger.warning("⚠️  Voice Engine not loaded")
    
    logger.info("="*70)
    logger.info("🎉 ALL SYSTEMS ONLINE")
    logger.info("="*70)
    logger.info("📍 Backend API:  http://localhost:8000")
    logger.info("📍 API Docs:     http://localhost:8000/docs")
    logger.info("📍 AI Engine:    http://localhost:8000/api/ai")
    logger.info("📍 Voice Engine: http://localhost:8000/api/voice")
    logger.info("="*70)
    
    yield
    
    logger.info("🛑 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="AI Voice Calling Agent - Complete System",
    version="1.0.0",
    description="""
# 🤖 AI-Based Autonomous Voice Calling Agent

Complete integrated system for intelligent customer interaction.

## 🎯 Features
- **AI Intelligence**: Intent classification, sentiment analysis, multilingual NLP
- **Voice Processing**: Speech-to-text, text-to-speech, telephony integration
- **Campaign Management**: CSV upload, automated calling, callback scheduling
- **Customer Analytics**: Real-time insights, conversation tracking

## 👥 Team Contributions
| Component | Developer | Technology |
|-----------|-----------|------------|
| AI Engine | Omkar | ML Models, Gemini LLM, NLP |
| Voice Engine | Sameer | Sarvam STT/TTS, Exotel |
| Backend | Prathamesh | FastAPI, SQLAlchemy, SQLite |
| Frontend | Sandesh | React, TypeScript, Vite |

## 🔗 API Endpoints
- `/api/ai/*` - AI intelligence endpoints
- `/api/voice/*` - Voice processing endpoints
- `/customers` - Customer management
- `/campaigns` - Campaign management
- `/calls` - Call logging and tracking
- `/callbacks` - Callback scheduling

## 🚀 Quick Start
1. Upload customer CSV
2. Create campaign with product details
3. Start automated calling
4. Monitor real-time analytics
5. AI handles conversations intelligently
""",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Frontend on 5173
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
if customers_router:
    app.include_router(customers_router, tags=["Customers"])
if campaigns_router:
    app.include_router(campaigns_router, tags=["Campaigns"])
if calls_router:
    app.include_router(calls_router, tags=["Calls"])
if callbacks_router:
    app.include_router(callbacks_router, tags=["Callbacks"])
if ai_router:
    app.include_router(ai_router, tags=["AI Engine"])
if voice_router:
    app.include_router(voice_router, prefix="/api/voice", tags=["Voice Engine"])


@app.get("/", response_class=HTMLResponse)
async def root():
    """Stunning landing page."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Voice Calling Agent</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
            }
            .container {
                text-align: center;
                padding: 2rem;
                max-width: 800px;
            }
            h1 {
                font-size: 3.5rem;
                margin-bottom: 1rem;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            .subtitle {
                font-size: 1.5rem;
                opacity: 0.9;
                margin-bottom: 3rem;
            }
            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 1.5rem;
                margin: 3rem 0;
            }
            .feature {
                background: rgba(255,255,255,0.1);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                padding: 2rem;
                transition: transform 0.3s;
            }
            .feature:hover {
                transform: translateY(-5px);
                background: rgba(255,255,255,0.15);
            }
            .feature-icon {
                font-size: 3rem;
                margin-bottom: 1rem;
            }
            .cta {
                display: flex;
                gap: 1rem;
                justify-content: center;
                margin-top: 3rem;
            }
            .btn {
                padding: 1rem 2rem;
                font-size: 1.1rem;
                border: 2px solid white;
                border-radius: 50px;
                text-decoration: none;
                color: white;
                transition: all 0.3s;
                display: inline-block;
            }
            .btn-primary {
                background: white;
                color: #667eea;
            }
            .btn:hover {
                transform: scale(1.05);
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            }
            .status {
                margin-top: 3rem;
                padding: 1rem;
                background: rgba(255,255,255,0.1);
                border-radius: 10px;
            }
            .status-item {
                display: inline-block;
                margin: 0.5rem 1rem;
            }
            .status-dot {
                display: inline-block;
                width: 10px;
                height: 10px;
                border-radius: 50%;
                background: #4ade80;
                margin-right: 0.5rem;
                animation: pulse 2s infinite;
            }
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 AI Voice Calling Agent</h1>
            <p class="subtitle">Autonomous Customer Interaction System</p>
            
            <div class="features">
                <div class="feature">
                    <div class="feature-icon">🧠</div>
                    <h3>AI Intelligence</h3>
                    <p>Intent & Sentiment Analysis</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🎙️</div>
                    <h3>Voice Processing</h3>
                    <p>STT/TTS with Telephony</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">📊</div>
                    <h3>Campaign Management</h3>
                    <p>Automated Calling & Analytics</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🌍</div>
                    <h3>Multilingual</h3>
                    <p>English, Hindi, Marathi</p>
                </div>
            </div>
            
            <div class="cta">
                <a href="/docs" class="btn btn-primary">📚 API Documentation</a>
                <a href="http://localhost:5173" class="btn">🎨 Dashboard</a>
            </div>
            
            <div class="status">
                <div class="status-item">
                    <span class="status-dot"></span>
                    <strong>Backend API</strong>
                </div>
                <div class="status-item">
                    <span class="status-dot"></span>
                    <strong>AI Engine</strong>
                </div>
                <div class="status-item">
                    <span class="status-dot"></span>
                    <strong>Voice Engine</strong>
                </div>
            </div>
        </div>
    </body>
    </html>
    """


@app.get("/health")
async def health():
    """System health check."""
    return {
        "status": "healthy",
        "components": {
            "backend": "online",
            "ai_engine": "online" if ai_router else "offline",
            "voice_engine": "online" if voice_router else "offline",
        },
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting AI Voice Calling Agent...")
    logger.info("All team components integrated!")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
