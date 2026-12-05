"""
Unit and integration tests for the Voice Engine module.

Run with:  pytest tests/test_voice_engine.py -v

Tests that call real APIs are skipped unless SARVAM_API_KEY is set.
Exotel tests are always mocked — no real calls are placed.
"""

from __future__ import annotations

import asyncio
import base64
import io
import json
import os
import wave
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_wav_bytes(duration_ms: int = 500, sample_rate: int = 16000) -> bytes:
    """Generate a minimal silent WAV for testing."""
    num_samples = int(sample_rate * duration_ms / 1000)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * num_samples)
    return buf.getvalue()


def make_tts_response(text: str = "hello") -> dict:
    """Fake Sarvam TTS JSON response."""
    wav = make_wav_bytes(300)
    return {
        "request_id": "test-rid-tts",
        "audios": [base64.b64encode(wav).decode()],
    }


def make_stt_response(transcript: str = "नमस्ते") -> dict:
    """Fake Sarvam STT JSON response."""
    return {
        "request_id": "test-rid-stt",
        "transcript": transcript,
        "language_code": "hi-IN",
    }


# ---------------------------------------------------------------------------
# STT tests
# ---------------------------------------------------------------------------

class TestSarvamSTT:

    def test_import(self):
        from voice_engine.stt import SarvamSTT, STTResult, STTMode, LanguageCode
        assert SarvamSTT is not None
        assert STTMode.TRANSCRIBE == "transcribe"
        assert LanguageCode.HINDI == "hi-IN"
        assert LanguageCode.MARATHI == "mr-IN"

    def test_stt_result_dataclass(self):
        from voice_engine.stt import STTResult
        r = STTResult(transcript="hello", language_code="en-IN")
        assert r.success is True
        assert str(r) == "hello"

    def test_empty_transcript_not_success(self):
        from voice_engine.stt import STTResult
        r = STTResult(transcript="")
        assert r.success is False

    @pytest.mark.asyncio
    async def test_transcribe_bytes_success(self):
        from voice_engine.stt import SarvamSTT

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = make_stt_response("नमस्ते आप कैसे हैं")

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            stt = SarvamSTT(api_key="test-key")
            result = await stt.transcribe_bytes(make_wav_bytes())

        assert result.transcript == "नमस्ते आप कैसे हैं"
        assert result.language_code == "hi-IN"
        assert result.success is True

    @pytest.mark.asyncio
    async def test_transcribe_raises_on_http_error(self):
        from voice_engine.stt import SarvamSTT, STTError

        mock_resp = MagicMock()
        mock_resp.status_code = 403
        mock_resp.json.return_value = {
            "error": {"message": "Invalid API key", "code": "invalid_api_key_error"}
        }

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            stt = SarvamSTT(api_key="bad-key")
            with pytest.raises(STTError, match="403"):
                await stt.transcribe_bytes(make_wav_bytes())

    @pytest.mark.asyncio
    async def test_hinglish_mode(self):
        from voice_engine.stt import SarvamSTT, STTMode

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = make_stt_response("मेरा phone number है")

        captured_data = {}

        async def fake_post(url, **kwargs):
            captured_data.update(kwargs.get("data", {}))
            return mock_resp

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post = fake_post
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            stt = SarvamSTT(api_key="test-key")
            result = await stt.transcribe_hinglish(make_wav_bytes())

        assert result.success
        assert captured_data.get("mode") == STTMode.CODEMIX
        assert captured_data.get("language_code") == "hi-IN"


# ---------------------------------------------------------------------------
# TTS tests
# ---------------------------------------------------------------------------

class TestSarvamTTS:

    def test_import(self):
        from voice_engine.tts import SarvamTTS, TTSResult, TTSLanguage, TTSModel
        assert SarvamTTS is not None
        assert TTSLanguage.HINDI == "hi-IN"
        assert TTSModel.V4_FLASH == "bulbul:v4-flash"

    def test_tts_result_save(self, tmp_path):
        from voice_engine.tts import TTSResult
        wav = make_wav_bytes()
        r = TTSResult(audio_bytes=wav, codec="wav", sample_rate=22050)
        path = str(tmp_path / "out.wav")
        r.save(path)
        assert os.path.getsize(path) > 0

    @pytest.mark.asyncio
    async def test_synthesize_success(self):
        from voice_engine.tts import SarvamTTS

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = make_tts_response()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            tts = SarvamTTS(api_key="test-key")
            result = await tts.synthesize("नमस्ते", language_code="hi-IN")

        assert result.success
        assert len(result.audio_bytes) > 0

    @pytest.mark.asyncio
    async def test_synthesize_raises_on_error(self):
        from voice_engine.tts import SarvamTTS, TTSError

        mock_resp = MagicMock()
        mock_resp.status_code = 400
        mock_resp.json.return_value = {
            "error": {"message": "Invalid speaker", "code": "invalid_request_error"}
        }

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            tts = SarvamTTS(api_key="test-key")
            with pytest.raises(TTSError, match="400"):
                await tts.synthesize("test", language_code="hi-IN")

    @pytest.mark.asyncio
    async def test_synthesize_long_splits(self):
        """synthesize_long should split text > 2500 chars."""
        from voice_engine.tts import SarvamTTS

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = make_tts_response()

        call_count = 0

        async def fake_post(url, **kwargs):
            nonlocal call_count
            call_count += 1
            return mock_resp

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.post = fake_post
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            tts = SarvamTTS(api_key="test-key")
            long_text = "Hello world. " * 300   # ~3900 chars
            result = await tts.synthesize_long(long_text, language_code="en-IN")

        assert result.success
        assert call_count >= 2   # must have split

    @pytest.mark.asyncio
    async def test_text_too_long_raises(self):
        from voice_engine.tts import SarvamTTS, TTSError
        tts = SarvamTTS(api_key="test-key")
        long = "x" * 2501
        with pytest.raises(TTSError, match="2500"):
            await tts.synthesize(long, language_code="hi-IN")


# ---------------------------------------------------------------------------
# Audio processor tests
# ---------------------------------------------------------------------------

class TestAudioProcessor:

    def test_pcm_roundtrip(self):
        from voice_engine.audio_processor import AudioProcessor
        wav = make_wav_bytes(200, 16000)
        pcm, rate, ch = AudioProcessor.wav_to_pcm(wav)
        assert rate == 16000
        assert ch == 1
        rebuilt = AudioProcessor.pcm_to_wav(pcm, sample_rate=16000, num_channels=1)
        assert rebuilt[:4] == b"RIFF"

    def test_mulaw_roundtrip(self):
        from voice_engine.audio_processor import AudioProcessor
        wav = make_wav_bytes(100, 8000)
        pcm, _, _ = AudioProcessor.wav_to_pcm(wav)
        mulaw = AudioProcessor.pcm_to_mulaw(pcm)
        back = AudioProcessor.mulaw_to_pcm(mulaw)
        # lengths should match after round-trip (µ-law is 8-bit → 2 bytes per sample)
        assert len(back) == len(pcm)

    def test_resample(self):
        from voice_engine.audio_processor import AudioProcessor
        wav = make_wav_bytes(100, 16000)
        pcm, _, _ = AudioProcessor.wav_to_pcm(wav)
        resampled = AudioProcessor.resample(pcm, 16000, 8000)
        # 8kHz should produce ~half the bytes of 16kHz
        assert len(resampled) < len(pcm)

    def test_silence_detection(self):
        from voice_engine.audio_processor import AudioProcessor
        silent_pcm = b"\x00\x00" * 1600
        assert AudioProcessor.is_silent(silent_pcm) is True

    def test_duration_ms(self):
        from voice_engine.audio_processor import AudioProcessor
        wav = make_wav_bytes(500, 16000)
        dur = AudioProcessor.duration_ms(wav)
        assert 490 <= dur <= 510   # allow ±10 ms

    def test_normalise_for_sarvam(self):
        from voice_engine.audio_processor import AudioProcessor
        # stereo 44100 Hz → should come out as mono 16000
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(b"\x00\x00" * 44100 * 2)
        stereo_wav = buf.getvalue()
        normalised = AudioProcessor.normalise_for_sarvam(stereo_wav)
        _, rate, ch = AudioProcessor.wav_to_pcm(normalised)
        assert rate == 16000
        assert ch == 1


# ---------------------------------------------------------------------------
# Telephony tests (mocked — no real calls)
# ---------------------------------------------------------------------------

class TestExotelClient:

    def test_import(self):
        from voice_engine.telephony import ExotelClient, CallStatus, CallResult
        assert ExotelClient is not None
        assert CallStatus.QUEUED == "queued"

    def _make_client(self):
        from voice_engine.telephony import ExotelClient
        return ExotelClient(
            api_key="key", api_token="token",
            account_sid="sid", exophone="+914000000000",
        )

    @pytest.mark.asyncio
    async def test_call_success(self):
        from voice_engine.telephony import ExotelClient

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "Call": {
                "Sid": "CA123", "Status": "queued",
                "From": "+919876543210", "To": "+919000000000",
                "PhoneNumberSid": "+914000000000",
                "DateCreated": "2025-01-01 10:00:00",
            }
        }

        with patch("httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_cls.return_value = mock_client

            client = self._make_client()
            result = await client.call("+919876543210", "+919000000000")

        assert result.call_sid == "CA123"
        assert result.status == "queued"
        assert result.success is True

    @pytest.mark.asyncio
    async def test_call_raises_on_error(self):
        from voice_engine.telephony import ExotelClient, ExotelError

        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_resp.json.return_value = {"message": "Unauthorized"}

        with patch("httpx.AsyncClient") as mock_cls:
            mock_client = AsyncMock()
            mock_client.post = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_cls.return_value = mock_client

            client = self._make_client()
            with pytest.raises(ExotelError, match="401"):
                await client.call("+919876543210", "+919000000000")

    def test_parse_webhook(self):
        from voice_engine.telephony import ExotelClient
        payload = {
            "CallSid": "CA999",
            "Status": "completed",
            "From": "+919876543210",
            "To": "+919000000000",
            "CallerId": "+914000000000",
            "Duration": "45",
            "Direction": "outbound",
        }
        event = ExotelClient.parse_status_webhook(payload)
        assert event.call_sid == "CA999"
        assert event.status == "completed"
        assert event.duration == "45"


# ---------------------------------------------------------------------------
# Conversation engine tests
# ---------------------------------------------------------------------------

class TestVoiceConversationEngine:

    def _make_engine(self, ai_reply="आपकी मदद कैसे करूं?"):
        from voice_engine.stt import SarvamSTT
        from voice_engine.tts import SarvamTTS
        from voice_engine.conversation import VoiceConversationEngine

        stt = MagicMock(spec=SarvamSTT)
        tts = MagicMock(spec=SarvamTTS)

        async def ai(text):
            return ai_reply

        engine = VoiceConversationEngine(
            stt=stt, tts=tts, ai_handler=ai, telephony_mode=False
        )
        return engine, stt, tts

    @pytest.mark.asyncio
    async def test_process_audio_happy_path(self):
        from voice_engine.stt import STTResult
        from voice_engine.tts import TTSResult

        engine, stt, tts = self._make_engine("ठीक है, धन्यवाद")
        wav_audio = make_wav_bytes()

        stt.transcribe_bytes = AsyncMock(return_value=STTResult(
            transcript="नमस्ते", language_code="hi-IN"
        ))
        tts.synthesize = AsyncMock(return_value=TTSResult(
            audio_bytes=make_wav_bytes(), codec="wav", sample_rate=22050
        ))

        session = engine.create_session("s1", language_code="hi-IN")
        resp = await engine.process_audio(session, wav_audio)

        assert len(resp) > 0
        assert len(session.turns) == 1
        assert session.turns[0].user_text == "नमस्ते"
        assert session.turns[0].ai_text == "ठीक है, धन्यवाद"

    @pytest.mark.asyncio
    async def test_fallback_on_empty_transcript(self):
        from voice_engine.stt import STTResult
        from voice_engine.tts import TTSResult

        engine, stt, tts = self._make_engine()

        stt.transcribe_bytes = AsyncMock(return_value=STTResult(transcript=""))
        tts.synthesize = AsyncMock(return_value=TTSResult(
            audio_bytes=make_wav_bytes(), codec="wav", sample_rate=22050
        ))

        session = engine.create_session("s2")
        resp = await engine.process_audio(session, make_wav_bytes())
        # Should return fallback audio, not crash
        assert isinstance(resp, bytes)
        assert len(session.turns) == 0   # no turn recorded for empty transcript

    @pytest.mark.asyncio
    async def test_process_text_skips_stt(self):
        from voice_engine.tts import TTSResult

        engine, stt, tts = self._make_engine("Got it!")
        tts.synthesize = AsyncMock(return_value=TTSResult(
            audio_bytes=make_wav_bytes(), codec="wav", sample_rate=22050
        ))

        session = engine.create_session("s3")
        resp = await engine.process_text(session, "book a ticket")

        stt.transcribe_bytes.assert_not_called()
        assert isinstance(resp, bytes)


# ---------------------------------------------------------------------------
# Config tests
# ---------------------------------------------------------------------------

class TestVoiceEngineConfig:

    def test_from_env(self, monkeypatch):
        from voice_engine.config import VoiceEngineConfig
        monkeypatch.setenv("SARVAM_API_KEY", "test-sarvam")
        monkeypatch.setenv("EXOTEL_API_KEY", "ekey")
        monkeypatch.setenv("EXOTEL_API_TOKEN", "etoken")
        monkeypatch.setenv("EXOTEL_ACCOUNT_SID", "esid")
        monkeypatch.setenv("EXOTEL_EXOPHONE", "+914000000000")

        cfg = VoiceEngineConfig.from_env()
        assert cfg.sarvam_api_key == "test-sarvam"
        assert cfg.exotel_configured is True

    def test_missing_key_raises(self, monkeypatch):
        from voice_engine.config import VoiceEngineConfig
        monkeypatch.delenv("SARVAM_API_KEY", raising=False)
        with pytest.raises(EnvironmentError, match="SARVAM_API_KEY"):
            VoiceEngineConfig.from_env()


# ---------------------------------------------------------------------------
# Mock caller tests
# ---------------------------------------------------------------------------

class TestMockCaller:

    @pytest.mark.asyncio
    async def test_run_silent_demo(self, tmp_path):
        """MockCaller.run_silent_demo should produce a report with turns."""
        from voice_engine.mock_caller import MockCaller
        from voice_engine.stt import STTResult
        from voice_engine.tts import TTSResult

        wav_audio = make_wav_bytes()

        async def ai(text):
            return f"Echo: {text}"

        with patch("voice_engine.mock_caller.SarvamSTT") as MockSTT, \
             patch("voice_engine.mock_caller.SarvamTTS") as MockTTS:

            stt_instance = AsyncMock()
            stt_instance.transcribe_bytes = AsyncMock(
                return_value=STTResult(transcript="नमस्ते", language_code="hi-IN")
            )
            MockSTT.return_value = stt_instance

            tts_instance = AsyncMock()
            tts_instance.synthesize = AsyncMock(
                return_value=TTSResult(audio_bytes=wav_audio, codec="wav",
                                      sample_rate=22050)
            )
            tts_instance.synthesize_for_telephony = AsyncMock(
                return_value=TTSResult(audio_bytes=wav_audio, codec="wav",
                                      sample_rate=22050)
            )
            MockTTS.return_value = tts_instance

            caller = MockCaller(
                sarvam_api_key="test-key",
                ai_handler=ai,
                output_dir=str(tmp_path),
            )
            # Directly call process_text to avoid the full synthesize path
            caller._engine.tts.synthesize = tts_instance.synthesize
            report = await caller.run_silent_demo(language_code="hi-IN")

        assert report is not None
        assert isinstance(report.session_id, str)
