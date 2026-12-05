"""
AI Engine FastAPI Application.

Standalone AI engine server that can be integrated with voice engine.
"""

import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    HAS_FASTAPI = True
except ImportError:
    print("FastAPI not installed. Install with: pip install fastapi uvicorn")
    HAS_FASTAPI = False
    sys.exit(1)

from src.api.router import ai_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Voice Calling Agent - AI Engine",
    description="Intelligent conversation engine for autonomous voice calling",
    version="1.0.0"
)

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include AI router
app.include_router(ai_router)

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "AI Voice Calling Agent - AI Engine",
        "status": "online",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/ai/health"
    }

@app.get("/health")
async def health():
    """Global health check."""
    return {
        "status": "healthy",
        "service": "ai-engine"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting AI Engine server...")
    uvicorn.run(app, host="0.0.0.0", port=8001)
