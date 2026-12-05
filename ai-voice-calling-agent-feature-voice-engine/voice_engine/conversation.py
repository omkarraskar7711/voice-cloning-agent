"""
Real-time Voice Conversation Engine.

Orchestrates the full Voice-to-AI-to-Voice loop:
  1. Receive audio from caller (via Exotel WebSocket / upload)
  2. Transcribe with Sarvam STT
  3. Send transcript to AI (pluggable callable)
  4. Synthesise AI response with Sarvam TTS
  5. Return / stream audio back to caller

Designed to be called from a FastAPI WebSocket handler or HTTP endpoint.
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Optional

from .audio_processor import AudioProcessor
from .stt import SarvamSTT, STTError
from .tts import SarvamTTS, TTSError

logger = logging.getLogger(__name__)

# Type alias for the AI response function
# It receives the transcript and must return the AI reply text.
AIHandler = Callable[[str], Awaitable[str]]


@dataclass
class ConversationTurn:
    """One complete speak-listen-respond cycle."""
    turn_index: int
    user_text: str
    ai_text: str
    stt_language: Optional[str] = None
    latency_ms: int = 0


@dataclass
class ConversationSession:
    """Holds the state for one ongoing phone call / conversation."""
    session_id: str
    language_code: str = "hi-IN"
    turns: list = field(default_factory=list)
    started_at: float = field(default_factory=time.time)
    ended: bool = False

    @property
    def duration_s(self) -> float:
        return time.time() - self.started_at


class VoiceConversationEngine:
    """
    Coordinates STT → AI → TTS for one call session.

    Usage
    -----
    ::

        async def my_ai(transcript: str) -> str:
            # call your LLM / rule engine here
            return "Thank you for calling. How may I help?"

        engine = VoiceConversationEngine(
            stt=SarvamSTT(api_key="..."),
            tts=SarvamTTS(api_key="..."),
            ai_handler=my_ai,
        )
        session = engine.create_session("call_abc123", language_code="hi-IN")

        # Feed audio (bytes) received from Exotel, get audio back
        response_audio = await engine.process_audio(session, audio_bytes)
    """

    def __init__(
        self,
        stt: SarvamSTT,
        tts: SarvamTTS,
        ai_handler: AIHandler,
        *,
        telephony_mode: bool = True,
        fallback_message: str = "क्षमा करें, मुझे समझ नहीं आया। कृपया दोबारा बोलें।",
        error_message: str = "तकनीकी समस्या है। कृपया थोड़ी देर बाद कॉल करें।",
    ) -> None:
        """
        Parameters
        ----------
        stt:
            Configured :class:`SarvamSTT` instance.
        tts:
            Configured :class:`SarvamTTS` instance.
        ai_handler:
            Async callable that accepts a transcript string and returns a
            reply string.
        telephony_mode:
            When True, STT audio is normalised to 16 kHz mono before
            submission and TTS output is produced at 8 kHz µ-law.
        fallback_message:
            Spoken when STT returns an empty transcript.
        error_message:
            Spoken when an unrecoverable error occurs.
        """
        self.stt = stt
        self.tts = tts
        self.ai_handler = ai_handler
        self.telephony_mode = telephony_mode
        self.fallback_message = fallback_message
        self.error_message = error_message
        self._audio_processor = AudioProcessor()

    # ------------------------------------------------------------------
    # Session management
    # ------------------------------------------------------------------

    def create_session(
        self,
        session_id: str,
        *,
        language_code: str = "hi-IN",
    ) -> ConversationSession:
        """Create and return a new :class:`ConversationSession`."""
        session = ConversationSession(
            session_id=session_id,
            language_code=language_code,
        )
        logger.info("Session created: %s (lang=%s)", session_id, language_code)
        return session

    # ------------------------------------------------------------------
    # Core pipeline
    # ------------------------------------------------------------------

    async def process_audio(
        self,
        session: ConversationSession,
        audio_bytes: bytes,
        *,
        filename: str = "audio.wav",
    ) -> bytes:
        """
        Run one full Voice-AI-Voice cycle.

        Parameters
        ----------
        session:
            Active :class:`ConversationSession`.
        audio_bytes:
            Raw audio received from the caller.
        filename:
            Filename hint for the STT upload (affects codec detection).

        Returns
        -------
        bytes
            Audio bytes ready to be sent back to the caller.
            Format depends on ``telephony_mode``: µ-law at 8 kHz when True,
            WAV at 22 kHz otherwise.
        """
        t0 = time.monotonic()

        # 1 ── Pre-process audio for STT
        processed_audio = self._prepare_for_stt(audio_bytes)

        # 2 ── Speech → Text
        try:
            stt_result = await self.stt.transcribe_bytes(
                processed_audio,
                filename=filename,
                language_code=session.language_code,
            )
            transcript = stt_result.transcript.strip()
            lang_detected = stt_result.language_code or session.language_code
        except STTError as exc:
            logger.error("[%s] STT failed: %s", session.session_id, exc)
            return await self._speak_error(session)

        if not transcript:
            logger.debug("[%s] Empty transcript — returning fallback",
                         session.session_id)
            return await self._speak(session, self.fallback_message)

        logger.info("[%s] STT: %r (lang=%s)", session.session_id,
                    transcript[:80], lang_detected)

        # 3 ── AI processing
        try:
            ai_reply = await self.ai_handler(transcript)
        except Exception as exc:
            logger.error("[%s] AI handler failed: %s", session.session_id, exc)
            return await self._speak_error(session)

        logger.info("[%s] AI: %r", session.session_id, ai_reply[:80])

        # 4 ── Text → Speech
        response_audio = await self._speak(session, ai_reply)

        # 5 ── Record turn
        latency_ms = int((time.monotonic() - t0) * 1000)
        session.turns.append(
            ConversationTurn(
                turn_index=len(session.turns),
                user_text=transcript,
                ai_text=ai_reply,
                stt_language=lang_detected,
                latency_ms=latency_ms,
            )
        )
        logger.debug("[%s] Turn %d complete in %d ms",
                     session.session_id, len(session.turns) - 1, latency_ms)

        return response_audio

    async def process_text(
        self,
        session: ConversationSession,
        transcript: str,
    ) -> bytes:
        """
        Skip STT — feed a transcript directly to AI and return audio.

        Useful for testing or when the calling platform provides its own STT.
        """
        ai_reply = await self.ai_handler(transcript)
        return await self._speak(session, ai_reply)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _prepare_for_stt(self, audio_bytes: bytes) -> bytes:
        """Normalise audio to 16 kHz mono WAV for Sarvam STT."""
        if not self.telephony_mode:
            return audio_bytes
        try:
            # Only process WAV files here; other formats sent as-is
            if audio_bytes[:4] == b"RIFF":
                return AudioProcessor.normalise_for_sarvam(audio_bytes)
        except Exception as exc:
            logger.warning("Audio pre-processing failed, sending raw: %s", exc)
        return audio_bytes

    async def _speak(self, session: ConversationSession, text: str) -> bytes:
        """Synthesise *text* and return audio bytes."""
        try:
            if self.telephony_mode:
                result = await self.tts.synthesize_for_telephony(
                    text, language_code=session.language_code
                )
            else:
                result = await self.tts.synthesize(
                    text, language_code=session.language_code
                )
            return result.audio_bytes
        except TTSError as exc:
            logger.error("[%s] TTS failed: %s", session.session_id, exc)
            return b""

    async def _speak_error(self, session: ConversationSession) -> bytes:
        """Synthesise the error message."""
        return await self._speak(session, self.error_message)
