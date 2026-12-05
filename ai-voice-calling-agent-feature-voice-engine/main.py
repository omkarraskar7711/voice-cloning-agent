"""
Entry point for the AI Voice Calling Agent server.

Start the server:
    uvicorn main:app --reload --port 8000

Or with environment variables inline:
    SARVAM_API_KEY=xxx uvicorn main:app --reload
"""

from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI

# Load .env if present (safe no-op when the file doesn't exist)
load_dotenv()

from voice_engine.router import voice_router   # noqa: E402

logging.basicConfig(
    level=os.environ.get("VOICE_LOG_LEVEL", "INFO"),
    format="%(asctime)s  %(name)-25s  %(levelname)s  %(message)s",
)

app = FastAPI(
    title="AI Voice Calling Agent",
    description=(
        "Voice pipeline: Sarvam STT (Saaras v4) + Sarvam TTS (Bulbul v4 Flash) "
        "+ Exotel outbound telephony."
    ),
    version="1.0.0",
)

app.include_router(voice_router, prefix="/voice")


@app.get("/")
async def root():
    return {
        "service": "AI Voice Calling Agent",
        "voice_engine": "online",
        "docs": "/docs",
    }
