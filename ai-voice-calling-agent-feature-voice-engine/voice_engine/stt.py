"""
Speech-to-Text module using Sarvam AI Saaras v4.

Endpoint : POST https://api.sarvam.ai/speech-to-text
Auth     : api-subscription-key header
Docs     : https://docs.sarvam.ai/api-reference/speech-to-text/transcribe
"""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

SARVAM_STT_URL = "https://api.sarvam.ai/speech-to-text"


# ---------------------------------------------------------------------------
# Enumerations (mirror Sarvam API values exactly)
# ---------------------------------------------------------------------------

class STTMode(str, Enum):
    """Transcription output mode supported by saaras:v4."""
    TRANSCRIBE = "transcribe"   # standard — default
    TRANSLATE  = "translate"    # translate to English
    VERBATIM   = "verbatim"     # exact spoken words, no normalisation
    TRANSLIT   = "translit"     # romanised output
    CODEMIX    = "codemix"      # Indic script + English words in English


class LanguageCode(str, Enum):
    """BCP-47 language codes accepted by Sarvam STT."""
    UNKNOWN  = "unknown"   # auto-detect
    HINDI    = "hi-IN"
    MARATHI  = "mr-IN"
    ENGLISH  = "en-IN"
    BENGALI  = "bn-IN"
    KANNADA  = "kn-IN"
    MALAYALAM = "ml-IN"
    ODIA     = "od-IN"
    PUNJABI  = "pa-IN"
    TAMIL    = "ta-IN"
    TELUGU   = "te-IN"
    GUJARATI = "gu-IN"
    ASSAMESE = "as-IN"
    URDU     = "ur-IN"
    NEPALI   = "ne-IN"


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------

@dataclass
class STTResult:
    """Structured result returned by :class:`SarvamSTT`."""
    transcript: str
    language_code: Optional[str] = None
    request_id: Optional[str] = None
    language_probability: Optional[float] = None
    raw_response: dict = field(default_factory=dict)

    @property
    def success(self) -> bool:
        return bool(self.transcript)

    def __str__(self) -> str:
        return self.transcript


# ---------------------------------------------------------------------------
# Main client
# ---------------------------------------------------------------------------

class SarvamSTT:
    """
    Wraps the Sarvam AI Saaras v4 speech-to-text endpoint.

    Usage
    -----
    ::

        stt = SarvamSTT(api_key="your-key")

        # From a file path
        result = await stt.transcribe_file("audio.wav", language="hi-IN")

        # From raw bytes already in memory
        result = await stt.transcribe_bytes(audio_bytes, filename="clip.wav")

        print(result.transcript)
    """

    MODEL = "saaras:v4"

    def __init__(
        self,
        api_key: str,
        *,
        timeout: float = 60.0,
        default_language: str = LanguageCode.UNKNOWN,
        default_mode: str = STTMode.TRANSCRIBE,
    ) -> None:
        """
        Parameters
        ----------
        api_key:
            Sarvam API subscription key.
        timeout:
            HTTP timeout in seconds (default 60 — audio uploads can be slow).
        default_language:
            BCP-47 code used when ``language_code`` is not specified per call.
            Defaults to ``"unknown"`` so the API auto-detects.
        default_mode:
            Output mode applied when ``mode`` is not specified per call.
        """
        self._api_key = api_key
        self._timeout = timeout
        self.default_language = default_language
        self.default_mode = default_mode

    # ------------------------------------------------------------------
    # Public async API
    # ------------------------------------------------------------------

    async def transcribe_file(
        self,
        file_path: str,
        *,
        language_code: Optional[str] = None,
        mode: Optional[str] = None,
        keyterms: Optional[list[str]] = None,
    ) -> STTResult:
        """
        Transcribe audio from a file on disk.

        Parameters
        ----------
        file_path:
            Path to the audio file (WAV, MP3, OGG, FLAC, etc.).
        language_code:
            BCP-47 language hint.  Omit to auto-detect.
        mode:
            Output mode (transcribe / translate / verbatim / translit / codemix).
        keyterms:
            Up to 50 domain terms to bias recognition toward.
        """
        with open(file_path, "rb") as fh:
            audio_bytes = fh.read()
            filename = file_path.split("/")[-1].split("\\")[-1]
        return await self.transcribe_bytes(
            audio_bytes,
            filename=filename,
            language_code=language_code,
            mode=mode,
            keyterms=keyterms,
        )

    async def transcribe_bytes(
        self,
        audio_bytes: bytes,
        *,
        filename: str = "audio.wav",
        language_code: Optional[str] = None,
        mode: Optional[str] = None,
        keyterms: Optional[list[str]] = None,
    ) -> STTResult:
        """
        Transcribe audio supplied as raw bytes.

        The audio is sent as ``multipart/form-data`` which is the only
        content-type Saaras accepts.

        Parameters
        ----------
        audio_bytes:
            Raw bytes of any supported audio format.
        filename:
            Filename hint included in the multipart upload.  The extension
            helps the server pick the right codec parser.
        language_code:
            BCP-47 language hint.  Falls back to ``self.default_language``.
        mode:
            Output mode.  Falls back to ``self.default_mode``.
        keyterms:
            Up to 50 terms (sent as a JSON-encoded array in one form field).
        """
        lang = language_code or self.default_language
        output_mode = mode or self.default_mode

        data: dict = {
            "model": self.MODEL,
            "language_code": lang,
            "mode": output_mode,
        }

        if keyterms:
            import json
            data["keyterms"] = json.dumps(keyterms[:50])

        files = {
            "file": (filename, io.BytesIO(audio_bytes), _mime_for(filename)),
        }

        headers = {"api-subscription-key": self._api_key}

        logger.debug(
            "STT request | model=%s lang=%s mode=%s bytes=%d",
            self.MODEL, lang, output_mode, len(audio_bytes),
        )

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    SARVAM_STT_URL,
                    headers=headers,
                    data=data,
                    files=files,
                )
            return self._parse_response(response)

        except httpx.TimeoutException as exc:
            raise STTError(f"Request timed out after {self._timeout}s") from exc
        except httpx.RequestError as exc:
            raise STTError(f"Network error: {exc}") from exc

    async def transcribe_hinglish(
        self,
        audio_bytes: bytes,
        *,
        filename: str = "audio.wav",
    ) -> STTResult:
        """
        Convenience method: transcribe code-mixed Hindi+English speech.

        Uses ``mode=codemix`` with ``language_code=hi-IN``.
        """
        return await self.transcribe_bytes(
            audio_bytes,
            filename=filename,
            language_code=LanguageCode.HINDI,
            mode=STTMode.CODEMIX,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_response(response: httpx.Response) -> STTResult:
        """Convert the raw HTTP response into an :class:`STTResult`."""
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
            logger.error("STT API error %d: %s", response.status_code, error_msg)
            raise STTError(
                f"Sarvam STT returned HTTP {response.status_code}: {error_msg}"
            )

        transcript = body.get("transcript", "")
        if not transcript:
            logger.warning("STT returned an empty transcript (request_id=%s)",
                           body.get("request_id"))

        return STTResult(
            transcript=transcript,
            language_code=body.get("language_code"),
            request_id=body.get("request_id"),
            language_probability=body.get("language_probability"),
            raw_response=body,
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _mime_for(filename: str) -> str:
    """Return a sensible MIME type based on file extension."""
    ext = filename.rsplit(".", 1)[-1].lower()
    mime_map = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "ogg": "audio/ogg",
        "opus": "audio/opus",
        "flac": "audio/flac",
        "m4a": "audio/mp4",
        "mp4": "audio/mp4",
        "aac": "audio/aac",
        "amr": "audio/amr",
        "webm": "audio/webm",
    }
    return mime_map.get(ext, "application/octet-stream")


class STTError(Exception):
    """Raised when the Sarvam STT API returns an error or the network fails."""
