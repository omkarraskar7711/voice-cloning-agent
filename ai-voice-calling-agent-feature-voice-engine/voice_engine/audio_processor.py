"""
Audio processing utilities for the voice pipeline.

Handles:
  - Format conversion (WAV, MP3, µ-law, PCM)
  - Sample-rate conversion
  - Channel normalisation (stereo → mono)
  - Silence detection and trimming
  - Audio chunking for streaming
  - Level normalisation

Dependencies: stdlib ``wave`` + ``audioop`` (available as the
``audioop-lts`` backport on Python 3.13+).

Install the backport on Python 3.13+ with:
    pip install audioop-lts
"""

from __future__ import annotations

# audioop was removed from the standard library in Python 3.13.
# The 'audioop-lts' package is a pure-Python drop-in replacement.
try:
    import audioop
except ModuleNotFoundError:
    try:
        import audioop_lts as audioop  # type: ignore[no-redef]
    except ModuleNotFoundError:
        audioop = None  # type: ignore[assignment]

import io
import logging
import struct
import wave
from typing import Iterator, Optional

logger = logging.getLogger(__name__)


def _require_audioop():
    if audioop is None:
        raise RuntimeError(
            "audioop is not available.  On Python 3.13+ install the backport: "
            "pip install audioop-lts"
        )

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SILENCE_THRESHOLD = 500   # RMS below this → silence (0–32767 scale)
DEFAULT_CHUNK_MS  = 20    # streaming chunk size in milliseconds


class AudioProcessor:
    """
    Utility class for audio manipulation needed in a voice pipeline.

    All methods are synchronous and operate on raw bytes in memory, so they
    can be called from async code without blocking concerns at typical
    audio-chunk sizes.
    """

    # ------------------------------------------------------------------
    # Format conversion
    # ------------------------------------------------------------------

    @staticmethod
    def wav_to_pcm(wav_bytes: bytes) -> tuple[bytes, int, int]:
        """
        Extract raw PCM samples from a WAV byte string.

        Returns
        -------
        (pcm_bytes, sample_rate, num_channels)
        """
        with wave.open(io.BytesIO(wav_bytes)) as wf:
            sample_rate  = wf.getframerate()
            num_channels = wf.getnchannels()
            pcm_bytes    = wf.readframes(wf.getnframes())
        return pcm_bytes, sample_rate, num_channels

    @staticmethod
    def pcm_to_wav(
        pcm_bytes: bytes,
        *,
        sample_rate: int = 16000,
        num_channels: int = 1,
        sample_width: int = 2,  # 16-bit
    ) -> bytes:
        """
        Wrap raw PCM samples in a WAV container.

        Parameters
        ----------
        pcm_bytes:
            Raw 16-bit PCM samples.
        sample_rate:
            Samples per second.
        num_channels:
            1 = mono, 2 = stereo.
        sample_width:
            Bytes per sample (2 = 16-bit).
        """
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(num_channels)
            wf.setsampwidth(sample_width)
            wf.setframerate(sample_rate)
            wf.writeframes(pcm_bytes)
        return buf.getvalue()

    @staticmethod
    def mulaw_to_pcm(mulaw_bytes: bytes) -> bytes:
        """Convert 8-bit µ-law samples to 16-bit linear PCM."""
        _require_audioop()
        return audioop.ulaw2lin(mulaw_bytes, 2)

    @staticmethod
    def pcm_to_mulaw(pcm_bytes: bytes) -> bytes:
        """Convert 16-bit linear PCM to 8-bit µ-law."""
        _require_audioop()
        return audioop.lin2ulaw(pcm_bytes, 2)

    @staticmethod
    def alaw_to_pcm(alaw_bytes: bytes) -> bytes:
        """Convert 8-bit A-law samples to 16-bit linear PCM."""
        _require_audioop()
        return audioop.alaw2lin(alaw_bytes, 2)

    @staticmethod
    def pcm_to_alaw(pcm_bytes: bytes) -> bytes:
        """Convert 16-bit linear PCM to 8-bit A-law."""
        _require_audioop()
        return audioop.lin2alaw(pcm_bytes, 2)

    # ------------------------------------------------------------------
    # Channel / rate conversion
    # ------------------------------------------------------------------

    @staticmethod
    def stereo_to_mono(pcm_bytes: bytes, sample_width: int = 2) -> bytes:
        """
        Mix a stereo PCM stream down to mono by averaging the two channels.
        """
        _require_audioop()
        return audioop.tomono(pcm_bytes, sample_width, 0.5, 0.5)

    @staticmethod
    def resample(
        pcm_bytes: bytes,
        from_rate: int,
        to_rate: int,
        sample_width: int = 2,
    ) -> bytes:
        """
        Resample PCM audio from *from_rate* Hz to *to_rate* Hz.
        """
        if from_rate == to_rate:
            return pcm_bytes
        _require_audioop()
        resampled, _ = audioop.ratecv(
            pcm_bytes, sample_width, 1, from_rate, to_rate, None
        )
        return resampled

    @staticmethod
    def normalise_for_sarvam(wav_bytes: bytes) -> bytes:
        """
        Ensure the WAV bytes meet Sarvam STT requirements:
          - mono
          - 16 kHz sample rate
          - 16-bit PCM

        Returns a new WAV byte string.
        """
        pcm, rate, channels = AudioProcessor.wav_to_pcm(wav_bytes)
        if channels == 2:
            pcm = AudioProcessor.stereo_to_mono(pcm)
        if rate != 16000:
            pcm = AudioProcessor.resample(pcm, rate, 16000)
        return AudioProcessor.pcm_to_wav(pcm, sample_rate=16000, num_channels=1)

    @staticmethod
    def normalise_for_telephony(wav_bytes: bytes) -> bytes:
        """
        Convert WAV audio to 8 kHz mono PCM suitable for telephony / IVR.
        Returns raw µ-law bytes (no WAV header) ready for Exotel media streams.
        """
        pcm, rate, channels = AudioProcessor.wav_to_pcm(wav_bytes)
        if channels == 2:
            pcm = AudioProcessor.stereo_to_mono(pcm)
        if rate != 8000:
            pcm = AudioProcessor.resample(pcm, rate, 8000)
        return AudioProcessor.pcm_to_mulaw(pcm)

    # ------------------------------------------------------------------
    # Silence detection / trimming
    # ------------------------------------------------------------------

    @staticmethod
    def rms(pcm_bytes: bytes, sample_width: int = 2) -> float:
        """Return the RMS energy of a PCM chunk (0–32767 scale for 16-bit)."""
        if audioop is None:
            return 0.0
        try:
            return audioop.rms(pcm_bytes, sample_width)
        except Exception:
            return 0.0

    @staticmethod
    def is_silent(pcm_bytes: bytes, threshold: int = SILENCE_THRESHOLD) -> bool:
        """Return True when the audio chunk is below the silence threshold."""
        return AudioProcessor.rms(pcm_bytes) < threshold

    @staticmethod
    def trim_silence(
        pcm_bytes: bytes,
        sample_rate: int = 16000,
        threshold: int = SILENCE_THRESHOLD,
        frame_ms: int = 20,
        sample_width: int = 2,
    ) -> bytes:
        """
        Strip leading and trailing silence from a PCM byte string.

        Parameters
        ----------
        pcm_bytes:
            Raw 16-bit mono PCM.
        sample_rate:
            Sample rate used to calculate frame size.
        threshold:
            RMS below which a frame is considered silent.
        frame_ms:
            Analysis frame size in milliseconds.
        """
        frame_size = int(sample_rate * frame_ms / 1000) * sample_width
        frames = [
            pcm_bytes[i: i + frame_size]
            for i in range(0, len(pcm_bytes), frame_size)
        ]

        # Find first and last non-silent frames
        first = next(
            (i for i, f in enumerate(frames)
             if not AudioProcessor.is_silent(f, threshold)),
            0,
        )
        last = next(
            (i for i in range(len(frames) - 1, -1, -1)
             if not AudioProcessor.is_silent(frames[i], threshold)),
            len(frames) - 1,
        )
        return b"".join(frames[first: last + 1])

    # ------------------------------------------------------------------
    # Streaming / chunking
    # ------------------------------------------------------------------

    @staticmethod
    def chunk_pcm(
        pcm_bytes: bytes,
        sample_rate: int = 16000,
        chunk_ms: int = DEFAULT_CHUNK_MS,
        sample_width: int = 2,
    ) -> Iterator[bytes]:
        """
        Yield fixed-size PCM chunks suitable for streaming to a WebSocket.

        Parameters
        ----------
        pcm_bytes:
            Raw 16-bit PCM.
        sample_rate:
            Sample rate in Hz.
        chunk_ms:
            Chunk duration in milliseconds.
        """
        chunk_size = int(sample_rate * chunk_ms / 1000) * sample_width
        for i in range(0, len(pcm_bytes), chunk_size):
            yield pcm_bytes[i: i + chunk_size]

    # ------------------------------------------------------------------
    # Level normalisation
    # ------------------------------------------------------------------

    @staticmethod
    def normalise_volume(
        pcm_bytes: bytes,
        target_rms: int = 3000,
        sample_width: int = 2,
    ) -> bytes:
        """
        Scale audio so its RMS matches *target_rms*.
        """
        _require_audioop()
        current = AudioProcessor.rms(pcm_bytes, sample_width)
        if current == 0:
            return pcm_bytes
        factor = target_rms / current
        return audioop.mul(pcm_bytes, sample_width, factor)

    # ------------------------------------------------------------------
    # Audio duration
    # ------------------------------------------------------------------

    @staticmethod
    def duration_ms(wav_bytes: bytes) -> int:
        """Return the duration of a WAV file in milliseconds."""
        with wave.open(io.BytesIO(wav_bytes)) as wf:
            frames = wf.getnframes()
            rate   = wf.getframerate()
        return int(frames / rate * 1000)
