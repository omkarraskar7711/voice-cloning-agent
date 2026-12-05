"""
Text-to-Speech module using Sarvam AI Bulbul v4 Flash.

Endpoint : POST https://api.sarvam.ai/text-to-speech
Auth     : api-subscription-key header
Docs     : https://docs.sarvam.ai/api-reference/text-to-speech/convert
"""

from __future__ import annotations

import base64
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

SARVAM_TTS_URL = "https://api.sarvam.ai/text-to-speech"

# Bulbul supports up to 2 500 chars per request.
MAX_CHARS = 2500


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class TTSLanguage(str, Enum):
    """BCP-47 codes accepted by Bulbul TTS (11 languages)."""
    HINDI     = "hi-IN"
    ENGLISH   = "en-IN"
    MARATHI   = "mr-IN"
    BENGALI   = "bn-IN"
    GUJARATI  = "gu-IN"
    KANNADA   = "kn-IN"
    MALAYALAM = "ml-IN"
    ODIA      = "od-IN"
    PUNJABI   = "pa-IN"
    TAMIL     = "ta-IN"
    TELUGU    = "te-IN"


class TTSModel(str, Enum):
    """Available Bulbul model versions."""
    V3        = "bulbul:v3"
    V4_FLASH  = "bulbul:v4-flash"


class AudioCodec(str, Enum):
    """Output audio codec / container."""
    WAV     = "wav"       # default
    MP3     = "mp3"
    MULAW   = "mulaw"     # telephony — 8 kHz µ-law, good for Exotel/IVR
    ALAW    = "alaw"      # telephony — 8 kHz A-law
    LINEAR16 = "linear16" # raw PCM 16-bit
    OPUS    = "opus"
    FLAC    = "flac"
    AAC     = "aac"


# Speaker names for telephony-oriented voices (Bulbul v4-flash, Hindi+English)
TELEPHONY_SPEAKERS = {
    "hi-IN": "ritu_hi_customer",
    "en-IN": "simran_en_customer",
    "mr-IN": "ishita_mr_conversational",
    "bn-IN": "roopa_bn_conversational",
}


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------

@dataclass
class TTSResult:
    """Structured result returned by :class:`SarvamTTS`."""
    audio_bytes: bytes           # decoded WAV/MP3/µ-law/etc.
    codec: str                   # the codec that was requested
    sample_rate: int             # the sample rate that was requested
    request_id: Optional[str] = None
    raw_response: dict = field(default_factory=dict)

    @property
    def success(self) -> bool:
        return len(self.audio_bytes) > 0

    def save(self, path: str) -> None:
        """Write audio bytes to *path*."""
        with open(path, "wb") as fh:
            fh.write(self.audio_bytes)
        logger.debug("TTS audio saved to %s (%d bytes)", path, len(self.audio_bytes))


# ---------------------------------------------------------------------------
# Main client
# ---------------------------------------------------------------------------

class SarvamTTS:
    """
    Wraps the Sarvam AI Bulbul text-to-speech endpoint.

    Usage
    -----
    ::

        tts = SarvamTTS(api_key="your-key")
        result = await tts.synthesize("नमस्ते, आपका स्वागत है।", language="hi-IN")
        result.save("greeting.wav")

        # For telephony (8 kHz µ-law, suitable for Exotel IVR)
        result = await tts.synthesize_for_telephony("Hello, how can I help you?")
        result.save("ivr_greeting.wav")
    """

    def __init__(
        self,
        api_key: str,
        *,
        model: str = TTSModel.V4_FLASH,
        default_language: str = TTSLanguage.HINDI,
        default_speaker: Optional[str] = None,
        timeout: float = 30.0,
    ) -> None:
        """
        Parameters
        ----------
        api_key:
            Sarvam API subscription key.
        model:
            Bulbul model version.  ``"bulbul:v4-flash"`` is recommended for
            new integrations; it has 200+ persona voices.
        default_language:
            BCP-47 language code used when not specified per call.
        default_speaker:
            Voice name.  When *None* the API uses its own default.
        timeout:
            HTTP timeout in seconds.
        """
        self._api_key = api_key
        self.model = model
        self.default_language = default_language
        self.default_speaker = default_speaker
        self._timeout = timeout

    # ------------------------------------------------------------------
    # Public async API
    # ------------------------------------------------------------------

    async def synthesize(
        self,
        text: str,
        *,
        language_code: Optional[str] = None,
        speaker: Optional[str] = None,
        pace: float = 1.0,
        pitch: float = 0.0,
        loudness: float = 1.0,
        speech_sample_rate: int = 22050,
        output_audio_codec: str = AudioCodec.WAV,
        enable_preprocessing: bool = True,
    ) -> TTSResult:
        """
        Convert *text* to speech.

        Parameters
        ----------
        text:
            Text to synthesise (max 2 500 chars).  For longer content use
            :meth:`synthesize_long`.
        language_code:
            BCP-47 language of the text.
        speaker:
            Voice name.  Must be valid for the chosen model.
        pace:
            Speech speed (0.5 – 2.0).
        pitch:
            Pitch shift (−0.5 – 0.5).
        loudness:
            Volume multiplier (0.1 – 2.5).
        speech_sample_rate:
            Output sample rate in Hz.
        output_audio_codec:
            Audio format/container.
        enable_preprocessing:
            Normalise numbers, dates and English words before synthesis.
        """
        if len(text) > MAX_CHARS:
            raise TTSError(
                f"Text length {len(text)} exceeds Bulbul limit of {MAX_CHARS} chars. "
                "Use synthesize_long() for longer content."
            )

        lang = language_code or self.default_language
        spkr = speaker or self.default_speaker  # None → API default

        payload: dict = {
            "text": text,
            "language_code": lang,
            "model": self.model,
            "pace": pace,
            "pitch": pitch,
            "loudness": loudness,
            "speech_sample_rate": speech_sample_rate,
            "output_audio_codec": output_audio_codec,
            "enable_preprocessing": enable_preprocessing,
        }
        if spkr is not None:
            payload["speaker"] = spkr

        headers = {
            "api-subscription-key": self._api_key,
            "Content-Type": "application/json",
        }

        logger.debug(
            "TTS request | model=%s lang=%s speaker=%s chars=%d rate=%d codec=%s",
            self.model, lang, spkr, len(text), speech_sample_rate, output_audio_codec,
        )

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    SARVAM_TTS_URL, json=payload, headers=headers
                )
            return self._parse_response(response, output_audio_codec, speech_sample_rate)

        except httpx.TimeoutException as exc:
            raise TTSError(f"Request timed out after {self._timeout}s") from exc
        except httpx.RequestError as exc:
            raise TTSError(f"Network error: {exc}") from exc

    async def synthesize_for_telephony(
        self,
        text: str,
        *,
        language_code: Optional[str] = None,
        speaker: Optional[str] = None,
    ) -> TTSResult:
        """
        Convenience wrapper optimised for telephony (Exotel IVR / PSTN).

        Produces 8 kHz µ-law audio — the native format for most telephone
        switching equipment and Exotel's media stream.

        Parameters
        ----------
        text:
            Text to speak (max 2 500 chars).
        language_code:
            Defaults to ``self.default_language``.
        speaker:
            Defaults to a telephony-suited voice for the chosen language.
        """
        lang = language_code or self.default_language
        default_telephony_speaker = TELEPHONY_SPEAKERS.get(lang, "simran_en_customer")
        spkr = speaker or default_telephony_speaker

        return await self.synthesize(
            text,
            language_code=lang,
            speaker=spkr,
            pace=0.9,              # slightly slower for telephony clarity
            speech_sample_rate=8000,
            output_audio_codec=AudioCodec.MULAW,
            enable_preprocessing=True,
        )

    async def synthesize_long(
        self,
        text: str,
        *,
        language_code: Optional[str] = None,
        speaker: Optional[str] = None,
        **kwargs,
    ) -> TTSResult:
        """
        Handle texts longer than 2 500 chars by splitting into chunks,
        synthesising each chunk, and concatenating the raw audio bytes.

        The result uses WAV format.  The WAV header from the first chunk is
        kept and subsequent chunks have their 44-byte headers stripped so the
        final bytes form a valid single WAV file.
        """
        chunks = _split_text(text, MAX_CHARS)
        logger.debug("synthesize_long: splitting %d chars into %d chunks",
                     len(text), len(chunks))

        all_audio = b""
        last_result: Optional[TTSResult] = None

        for i, chunk in enumerate(chunks):
            result = await self.synthesize(
                chunk,
                language_code=language_code,
                speaker=speaker,
                output_audio_codec=AudioCodec.WAV,
                **kwargs,
            )
            audio = result.audio_bytes
            if i > 0 and audio[:4] == b"RIFF":
                # Strip 44-byte WAV header from subsequent chunks
                audio = audio[44:]
            all_audio += audio
            last_result = result

        if last_result is None:
            raise TTSError("No chunks were synthesised")

        # Patch the RIFF chunk size in the header of the concatenated audio
        total = len(all_audio)
        if all_audio[:4] == b"RIFF":
            all_audio = (
                all_audio[:4]
                + (total - 8).to_bytes(4, "little")
                + all_audio[8:40]
                + (total - 44).to_bytes(4, "little")
                + all_audio[44:]
            )

        return TTSResult(
            audio_bytes=all_audio,
            codec=AudioCodec.WAV,
            sample_rate=last_result.sample_rate,
            request_id=last_result.request_id,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_response(
        response: httpx.Response,
        codec: str,
        sample_rate: int,
    ) -> TTSResult:
        try:
            body = response.json()
        except Exception:
            body = {}

        if response.status_code != 200:
            error_msg = (
                body.get("error", {}).get("message", response.text)
                if isinstance(body, dict)
                else response.text
            )
            logger.error("TTS API error %d: %s", response.status_code, error_msg)
            raise TTSError(
                f"Sarvam TTS returned HTTP {response.status_code}: {error_msg}"
            )

        audios: list = body.get("audios", [])
        if not audios:
            raise TTSError("Sarvam TTS returned no audio data")

        # Decode all base64 segments and concatenate
        audio_bytes = b"".join(base64.b64decode(seg) for seg in audios)

        return TTSResult(
            audio_bytes=audio_bytes,
            codec=codec,
            sample_rate=sample_rate,
            request_id=body.get("request_id"),
            raw_response=body,
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _split_text(text: str, max_chars: int) -> list[str]:
    """
    Split *text* into chunks of at most *max_chars*, preferring sentence
    boundaries (``।``, ``.``, ``!``, ``?``) or word boundaries.
    """
    if len(text) <= max_chars:
        return [text]

    chunks: list[str] = []
    while text:
        if len(text) <= max_chars:
            chunks.append(text)
            break
        # Try to cut at a sentence boundary within the limit
        slice_ = text[:max_chars]
        cut = -1
        for sep in ("।", ".", "!", "?", "\n"):
            idx = slice_.rfind(sep)
            if idx > cut:
                cut = idx
        if cut == -1:
            # Fall back to last space
            cut = slice_.rfind(" ")
        if cut <= 0:
            cut = max_chars - 1
        chunks.append(text[: cut + 1].strip())
        text = text[cut + 1 :].strip()

    return [c for c in chunks if c]


class TTSError(Exception):
    """Raised when the Sarvam TTS API returns an error or the network fails."""
