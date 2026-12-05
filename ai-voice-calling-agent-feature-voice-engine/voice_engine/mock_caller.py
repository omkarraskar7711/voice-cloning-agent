"""
Mock Calling module for local demonstrations and CI testing.

Simulates a complete outbound call without touching real telephony infrastructure.

Features:
  - Loads a WAV file (or generates synthetic test audio) as "caller audio"
  - Runs the full STT → AI → TTS pipeline
  - Saves the AI-spoken response to a WAV file
  - Prints a formatted call transcript
  - Reports call metrics (latency, duration)
"""

from __future__ import annotations

import asyncio
import io
import logging
import math
import os
import struct
import time
import wave
from dataclasses import dataclass, field
from typing import Awaitable, Callable, Optional

from .conversation import ConversationSession, VoiceConversationEngine
from .stt import SarvamSTT
from .tts import SarvamTTS

logger = logging.getLogger(__name__)

AIHandler = Callable[[str], Awaitable[str]]


@dataclass
class MockCallReport:
    """Summary of a mock call run."""
    session_id: str
    total_turns: int
    total_duration_s: float
    turns: list = field(default_factory=list)   # list of ConversationTurn
    output_audio_path: Optional[str] = None

    def print_summary(self) -> None:
        print("\n" + "=" * 60)
        print(f"  MOCK CALL REPORT  |  session={self.session_id}")
        print("=" * 60)
        for t in self.turns:
            print(f"  [{t.turn_index}] USER : {t.user_text}")
            print(f"       AI   : {t.ai_text}")
            print(f"       latency={t.latency_ms} ms  lang={t.stt_language}")
            print()
        print(f"  Turns   : {self.total_turns}")
        print(f"  Duration: {self.total_duration_s:.1f}s")
        if self.output_audio_path:
            print(f"  Audio   : {self.output_audio_path}")
        print("=" * 60 + "\n")


class MockCaller:
    """
    Simulates an inbound call for demonstration or integration testing.

    Usage
    -----
    ::

        async def my_ai(text: str) -> str:
            return f"You said: {text}"

        caller = MockCaller(
            sarvam_api_key="key",
            ai_handler=my_ai,
        )

        # Run with a real WAV file
        report = await caller.run(audio_file="sample_hi.wav")
        report.print_summary()

        # Run with synthetic silence (no real audio file needed)
        report = await caller.run_silent_demo(language_code="hi-IN")
    """

    GREETING_TEXTS = {
        "hi-IN": "नमस्ते, मैं आपकी कैसे मदद कर सकता हूँ?",
        "en-IN": "Hello, how can I assist you today?",
        "mr-IN": "नमस्कार, मी तुमची कशी मदत करू शकतो?",
    }

    def __init__(
        self,
        sarvam_api_key: str,
        ai_handler: AIHandler,
        *,
        language_code: str = "hi-IN",
        output_dir: str = "mock_call_output",
        telephony_mode: bool = False,   # False → WAV output for easy playback
    ) -> None:
        self._api_key = sarvam_api_key
        self._language_code = language_code
        self._output_dir = output_dir
        self._telephony_mode = telephony_mode

        self._stt = SarvamSTT(api_key=sarvam_api_key)
        self._tts = SarvamTTS(api_key=sarvam_api_key)
        self._engine = VoiceConversationEngine(
            stt=self._stt,
            tts=self._tts,
            ai_handler=ai_handler,
            telephony_mode=telephony_mode,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def run(
        self,
        audio_file: str,
        *,
        session_id: Optional[str] = None,
        language_code: Optional[str] = None,
        save_response: bool = True,
    ) -> MockCallReport:
        """
        Simulate a call using the given audio file as caller input.

        Parameters
        ----------
        audio_file:
            Path to a WAV (or any Sarvam-supported format) audio file.
        session_id:
            Identifier for this call.  Defaults to a timestamp-based ID.
        language_code:
            Language hint for STT.  Defaults to the instance default.
        save_response:
            If True, the TTS response audio is saved to *output_dir*.
        """
        sid = session_id or f"mock_{int(time.time())}"
        lang = language_code or self._language_code
        os.makedirs(self._output_dir, exist_ok=True)

        with open(audio_file, "rb") as fh:
            audio_bytes = fh.read()

        session = self._engine.create_session(sid, language_code=lang)
        filename = os.path.basename(audio_file)

        logger.info("Mock call start | session=%s file=%s lang=%s", sid, filename, lang)

        response_audio = await self._engine.process_audio(
            session, audio_bytes, filename=filename
        )

        output_path: Optional[str] = None
        if save_response and response_audio:
            output_path = os.path.join(self._output_dir, f"{sid}_response.wav")
            if not response_audio[:4] == b"RIFF":
                # Wrap µ-law or raw bytes in a WAV container for playback
                response_audio = _wrap_mulaw_in_wav(response_audio)
            with open(output_path, "wb") as fh:
                fh.write(response_audio)
            logger.info("Response audio saved: %s", output_path)

        session.ended = True
        return MockCallReport(
            session_id=sid,
            total_turns=len(session.turns),
            total_duration_s=session.duration_s,
            turns=list(session.turns),
            output_audio_path=output_path,
        )

    async def run_silent_demo(
        self,
        *,
        language_code: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> MockCallReport:
        """
        Run a demo call with no real audio input.

        Instead of using a microphone or file, this method:
          1. Synthesises a greeting in the target language using TTS.
          2. Feeds that greeting text directly to the AI (bypassing STT).
          3. Synthesises the AI reply.
          4. Saves both greeting and reply to files.

        Useful for end-to-end demos in environments without a microphone.
        """
        lang = language_code or self._language_code
        sid = session_id or f"mock_demo_{int(time.time())}"
        os.makedirs(self._output_dir, exist_ok=True)

        greeting_text = self.GREETING_TEXTS.get(lang, self.GREETING_TEXTS["en-IN"])
        session = self._engine.create_session(sid, language_code=lang)

        logger.info("Mock demo start | session=%s lang=%s", sid, lang)
        print(f"\n[MOCK CALL] Starting demo in '{lang}'")
        print(f"[MOCK CALL] Simulated user says: \"{greeting_text}\"")

        # Synthesise user side (for the demo file)
        user_audio_result = await self._tts.synthesize(
            greeting_text, language_code=lang
        )
        user_path = os.path.join(self._output_dir, f"{sid}_user_greeting.wav")
        user_audio_result.save(user_path)

        # Feed text directly to AI → TTS (skip STT since we have no real audio)
        response_audio = await self._engine.process_text(session, greeting_text)

        output_path: Optional[str] = None
        if response_audio:
            output_path = os.path.join(self._output_dir, f"{sid}_response.wav")
            if not response_audio[:4] == b"RIFF":
                response_audio = _wrap_mulaw_in_wav(response_audio)
            with open(output_path, "wb") as fh:
                fh.write(response_audio)

        session.ended = True
        return MockCallReport(
            session_id=sid,
            total_turns=len(session.turns),
            total_duration_s=session.duration_s,
            turns=list(session.turns),
            output_audio_path=output_path,
        )

    async def run_multi_turn_demo(
        self,
        conversation_script: list[str],
        *,
        language_code: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> MockCallReport:
        """
        Simulate a multi-turn conversation from a list of user utterances.

        Parameters
        ----------
        conversation_script:
            List of text strings, one per user turn.
        language_code:
            Language hint.
        session_id:
            Identifier for this call.
        """
        lang = language_code or self._language_code
        sid = session_id or f"mock_multi_{int(time.time())}"
        os.makedirs(self._output_dir, exist_ok=True)

        session = self._engine.create_session(sid, language_code=lang)
        logger.info("Multi-turn demo | session=%s turns=%d lang=%s",
                    sid, len(conversation_script), lang)

        for i, user_text in enumerate(conversation_script):
            print(f"\n[Turn {i + 1}] USER: {user_text}")
            response_audio = await self._engine.process_text(session, user_text)

            if response_audio:
                path = os.path.join(self._output_dir, f"{sid}_turn{i + 1}.wav")
                if not response_audio[:4] == b"RIFF":
                    response_audio = _wrap_mulaw_in_wav(response_audio)
                with open(path, "wb") as fh:
                    fh.write(response_audio)

            if session.turns:
                latest = session.turns[-1]
                print(f"[Turn {i + 1}]  AI : {latest.ai_text}")

        session.ended = True
        return MockCallReport(
            session_id=sid,
            total_turns=len(session.turns),
            total_duration_s=session.duration_s,
            turns=list(session.turns),
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _wrap_mulaw_in_wav(mulaw_bytes: bytes) -> bytes:
    """Wrap raw µ-law bytes in a minimal WAV header for file playback."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(1)   # µ-law is 8-bit
        wf.setframerate(8000)
        wf.writeframes(mulaw_bytes)
    return buf.getvalue()


def generate_tone_wav(
    frequency: int = 440,
    duration_ms: int = 1000,
    sample_rate: int = 16000,
    amplitude: int = 8000,
) -> bytes:
    """
    Generate a simple sine-wave tone as a WAV byte string.

    Useful for creating test audio without a microphone.

    Parameters
    ----------
    frequency:
        Tone frequency in Hz (440 = A4).
    duration_ms:
        Duration in milliseconds.
    sample_rate:
        Output sample rate.
    amplitude:
        Peak sample amplitude (0 – 32767 for 16-bit).
    """
    num_samples = int(sample_rate * duration_ms / 1000)
    samples = [
        int(amplitude * math.sin(2 * math.pi * frequency * i / sample_rate))
        for i in range(num_samples)
    ]
    raw_pcm = struct.pack(f"<{num_samples}h", *samples)
    return _pcm_to_wav(raw_pcm, sample_rate=sample_rate)


def _pcm_to_wav(pcm: bytes, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm)
    return buf.getvalue()
