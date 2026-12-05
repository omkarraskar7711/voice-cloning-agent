"""
FastAPI router for the Voice Engine.

Mounts under a FastAPI app with:
    app.include_router(voice_router, prefix="/voice")

Endpoints
---------
POST /voice/transcribe          — Upload audio, get transcript
POST /voice/synthesize          — POST JSON text, get audio back
POST /voice/call/initiate       — Start an Exotel outbound call
POST /voice/call/status         — Exotel call-status webhook
POST /voice/call/process-audio  — Receive caller audio, return AI response
POST /voice/mock/demo           — Run a mock demo (no real telephony)
GET  /voice/health              — Liveness probe
"""

from __future__ import annotations

import logging
import os
import uuid
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from .conversation import VoiceConversationEngine
from .mock_caller import MockCaller, generate_tone_wav
from .stt import LanguageCode, SarvamSTT, STTError, STTMode
from .telephony import CallStatusEvent, ExotelClient, ExotelError
from .tts import AudioCodec, SarvamTTS, TTSError, TTSLanguage

logger = logging.getLogger(__name__)
voice_router = APIRouter(tags=["voice-engine"])

# ---------------------------------------------------------------------------
# Dependency helpers — read credentials from environment variables
# ---------------------------------------------------------------------------

def _stt() -> SarvamSTT:
    key = os.environ.get("SARVAM_API_KEY", "")
    if not key:
        raise HTTPException(503, "SARVAM_API_KEY not configured")
    return SarvamSTT(api_key=key)


def _tts() -> SarvamTTS:
    key = os.environ.get("SARVAM_API_KEY", "")
    if not key:
        raise HTTPException(503, "SARVAM_API_KEY not configured")
    return SarvamTTS(api_key=key)


def _exotel() -> ExotelClient:
    return ExotelClient(
        api_key=os.environ.get("EXOTEL_API_KEY", ""),
        api_token=os.environ.get("EXOTEL_API_TOKEN", ""),
        account_sid=os.environ.get("EXOTEL_ACCOUNT_SID", ""),
        exophone=os.environ.get("EXOTEL_EXOPHONE", ""),
    )


def _default_ai_handler():
    """AI handler with real AI Engine integration."""
    try:
        # Try to import real AI integration
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ai_integration import ai_handler
        return ai_handler
    except ImportError:
        # Fallback to mock if integration not available
        async def _handler(transcript: str) -> str:
            return f"आपने कहा: {transcript}. हम जल्द आपसे संपर्क करेंगे।"
        return _handler


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------

class SynthesizeRequest(BaseModel):
    text: str
    language_code: str = TTSLanguage.HINDI
    speaker: Optional[str] = None
    pace: float = 1.0
    pitch: float = 0.0
    loudness: float = 1.0
    speech_sample_rate: int = 22050
    output_audio_codec: str = AudioCodec.WAV
    for_telephony: bool = False


class InitiateCallRequest(BaseModel):
    agent_number: str
    customer_number: str
    status_callback_url: Optional[str] = None
    record: bool = False
    flow_url: Optional[str] = None      # if set, uses call_with_flow


class MockDemoRequest(BaseModel):
    language_code: str = "hi-IN"
    conversation_script: Optional[list[str]] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@voice_router.get("/health")
async def health():
    """Liveness probe."""
    return {"status": "ok", "module": "voice-engine"}


@voice_router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    language_code: str = Form(LanguageCode.UNKNOWN),
    mode: str = Form(STTMode.TRANSCRIBE),
    keyterms: Optional[str] = Form(None),   # JSON array string
):
    """
    Transcribe uploaded audio using Sarvam Saaras v4.

    - **file**: audio file (WAV, MP3, OGG, FLAC, …)
    - **language_code**: BCP-47 code or ``unknown`` for auto-detect
    - **mode**: transcribe / translate / verbatim / translit / codemix
    - **keyterms**: JSON array of up to 50 domain terms
    """
    audio_bytes = await file.read()
    stt = _stt()

    parsed_keyterms: Optional[list[str]] = None
    if keyterms:
        import json
        try:
            parsed_keyterms = json.loads(keyterms)
        except Exception:
            raise HTTPException(400, "keyterms must be a JSON array of strings")

    try:
        result = await stt.transcribe_bytes(
            audio_bytes,
            filename=file.filename or "audio.wav",
            language_code=language_code,
            mode=mode,
            keyterms=parsed_keyterms,
        )
    except STTError as exc:
        raise HTTPException(502, str(exc))

    return {
        "transcript": result.transcript,
        "language_code": result.language_code,
        "request_id": result.request_id,
        "language_probability": result.language_probability,
    }


@voice_router.post("/synthesize")
async def synthesize_speech(body: SynthesizeRequest):
    """
    Convert text to speech using Sarvam Bulbul v4 Flash.

    Returns the audio as binary content with the appropriate MIME type.
    """
    tts = _tts()
    try:
        if body.for_telephony:
            result = await tts.synthesize_for_telephony(
                body.text,
                language_code=body.language_code,
                speaker=body.speaker,
            )
        else:
            result = await tts.synthesize(
                body.text,
                language_code=body.language_code,
                speaker=body.speaker,
                pace=body.pace,
                pitch=body.pitch,
                loudness=body.loudness,
                speech_sample_rate=body.speech_sample_rate,
                output_audio_codec=body.output_audio_codec,
            )
    except TTSError as exc:
        raise HTTPException(502, str(exc))

    mime = _codec_to_mime(result.codec)
    return Response(content=result.audio_bytes, media_type=mime)


@voice_router.post("/call/initiate")
async def initiate_call(body: InitiateCallRequest):
    """
    Initiate an outbound call via Exotel.

    If *flow_url* is provided the customer is connected to that ExoML flow.
    Otherwise a two-leg agent/customer call is placed.
    """
    exotel = _exotel()
    try:
        if body.flow_url:
            result = await exotel.call_with_flow(
                customer_number=body.customer_number,
                flow_url=body.flow_url,
                status_callback_url=body.status_callback_url,
            )
        else:
            result = await exotel.call(
                agent_number=body.agent_number,
                customer_number=body.customer_number,
                status_callback_url=body.status_callback_url,
                record=body.record,
            )
    except ExotelError as exc:
        raise HTTPException(502, str(exc))

    return {
        "call_sid": result.call_sid,
        "status": result.status,
        "success": result.success,
        "date_created": result.date_created,
    }


@voice_router.post("/call/status")
async def call_status_webhook(request: Request):
    """
    Exotel call-status webhook endpoint.

    Exotel POSTs form-encoded data here whenever a call changes state.
    Configure this URL as *StatusCallback* in your call initiation request.
    """
    form = await request.form()
    event: CallStatusEvent = ExotelClient.parse_status_webhook(dict(form))
    logger.info(
        "Call status | sid=%s status=%s from=%s to=%s duration=%s",
        event.call_sid, event.status, event.from_number,
        event.to_number, event.duration,
    )
    # Return 200 immediately so Exotel does not retry
    return JSONResponse({"received": True, "call_sid": event.call_sid})


@voice_router.post("/call/process-audio")
async def process_caller_audio(
    file: UploadFile = File(...),
    session_id: str = Form(...),
    language_code: str = Form("hi-IN"),
):
    """
    Receive caller audio from an Exotel media stream, run the full
    Voice → AI → Voice pipeline, and return spoken audio.

    Wire this endpoint to your ExoML app URL so Exotel posts audio here.
    """
    audio_bytes = await file.read()
    stt = _stt()
    tts = _tts()
    engine = VoiceConversationEngine(
        stt=stt, tts=tts, ai_handler=_default_ai_handler(),
        telephony_mode=True,
    )
    session = engine.create_session(session_id, language_code=language_code)
    response_audio = await engine.process_audio(
        session, audio_bytes, filename=file.filename or "audio.wav"
    )

    return Response(
        content=response_audio,
        media_type="audio/wav" if response_audio[:4] == b"RIFF" else "audio/basic",
    )


@voice_router.post("/mock/demo")
async def mock_demo(body: MockDemoRequest):
    """
    Run a demonstration call without real telephony.

    If *conversation_script* is provided, each item is treated as one user
    turn.  Otherwise a single greeting in the chosen language is used.
    """
    key = os.environ.get("SARVAM_API_KEY", "")
    if not key:
        raise HTTPException(503, "SARVAM_API_KEY not configured")

    caller = MockCaller(
        sarvam_api_key=key,
        ai_handler=_default_ai_handler(),
        language_code=body.language_code,
        output_dir="mock_call_output",
        telephony_mode=False,
    )

    if body.conversation_script:
        report = await caller.run_multi_turn_demo(
            body.conversation_script,
            language_code=body.language_code,
        )
    else:
        report = await caller.run_silent_demo(
            language_code=body.language_code,
        )

    return {
        "session_id": report.session_id,
        "total_turns": report.total_turns,
        "duration_s": round(report.total_duration_s, 2),
        "output_audio_path": report.output_audio_path,
        "turns": [
            {
                "turn": t.turn_index,
                "user": t.user_text,
                "ai": t.ai_text,
                "latency_ms": t.latency_ms,
            }
            for t in report.turns
        ],
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _codec_to_mime(codec: str) -> str:
    return {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "mulaw": "audio/basic",
        "alaw": "audio/x-alaw-basic",
        "linear16": "audio/l16",
        "opus": "audio/opus",
        "flac": "audio/flac",
        "aac": "audio/aac",
    }.get(codec, "application/octet-stream")
