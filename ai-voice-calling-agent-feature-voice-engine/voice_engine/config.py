"""
Voice Engine configuration.

All credentials and tunable settings are read from environment variables.
Create a .env file (never commit it) and load it with python-dotenv or
set the variables in your deployment environment.

Environment variables
---------------------
SARVAM_API_KEY          — Sarvam AI subscription key (required for STT + TTS)
EXOTEL_API_KEY          — Exotel API key
EXOTEL_API_TOKEN        — Exotel API token
EXOTEL_ACCOUNT_SID      — Exotel account SID
EXOTEL_EXOPHONE         — Virtual phone number (ExoPhone) used as caller ID
STATUS_CALLBACK_URL     — Public URL Exotel posts call-status events to
VOICE_DEFAULT_LANGUAGE  — Default BCP-47 language code (default: hi-IN)
VOICE_LOG_LEVEL         — Logging level (default: INFO)
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass


@dataclass
class VoiceEngineConfig:
    """Validated configuration for the voice engine."""

    # Sarvam AI
    sarvam_api_key: str

    # Exotel
    exotel_api_key: str
    exotel_api_token: str
    exotel_account_sid: str
    exotel_exophone: str

    # Operational
    status_callback_url: str = ""
    default_language: str = "hi-IN"
    log_level: str = "INFO"

    # STT defaults
    stt_model: str = "saaras:v4"
    stt_timeout: float = 60.0

    # TTS defaults
    tts_model: str = "bulbul:v4-flash"
    tts_timeout: float = 30.0
    tts_sample_rate: int = 22050

    @classmethod
    def from_env(cls) -> "VoiceEngineConfig":
        """
        Build a :class:`VoiceEngineConfig` from environment variables.

        Raises
        ------
        EnvironmentError
            If SARVAM_API_KEY is missing (the only hard requirement for the
            STT/TTS pipeline to function at all).
        """
        sarvam_key = os.environ.get("SARVAM_API_KEY", "")
        if not sarvam_key:
            raise EnvironmentError(
                "SARVAM_API_KEY is not set. "
                "Export it or add it to your .env file."
            )

        return cls(
            sarvam_api_key=sarvam_key,
            exotel_api_key=os.environ.get("EXOTEL_API_KEY", ""),
            exotel_api_token=os.environ.get("EXOTEL_API_TOKEN", ""),
            exotel_account_sid=os.environ.get("EXOTEL_ACCOUNT_SID", ""),
            exotel_exophone=os.environ.get("EXOTEL_EXOPHONE", ""),
            status_callback_url=os.environ.get("STATUS_CALLBACK_URL", ""),
            default_language=os.environ.get("VOICE_DEFAULT_LANGUAGE", "hi-IN"),
            log_level=os.environ.get("VOICE_LOG_LEVEL", "INFO"),
            tts_sample_rate=int(os.environ.get("TTS_SAMPLE_RATE", "22050")),
        )

    def configure_logging(self) -> None:
        """Apply the configured log level to the voice_engine logger."""
        level = getattr(logging, self.log_level.upper(), logging.INFO)
        logging.getLogger("voice_engine").setLevel(level)

    @property
    def exotel_configured(self) -> bool:
        """True when all four Exotel credentials are present."""
        return all([
            self.exotel_api_key,
            self.exotel_api_token,
            self.exotel_account_sid,
            self.exotel_exophone,
        ])
