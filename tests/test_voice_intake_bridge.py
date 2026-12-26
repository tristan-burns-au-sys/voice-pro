"""Tests for ``voice-pro`` speech-to-intake DTO bridge."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from intake_bridge.router import get_voice_intake_service, router, transcribe_audio_for_intake
from intake_bridge.service import VoiceIntakeBridgeService


@pytest.mark.asyncio
async def test_voice_bridge_transcribe_classify_and_require_confirmation() -> None:
    async def fake_asr(_data: bytes, _mime: str) -> dict[str, object]:
        return {"text": "Bug fix needed: login redirect fails on mobile", "language": "en", "confidence": 0.96}

    svc = VoiceIntakeBridgeService(asr_backend=fake_asr, max_bytes=1024)
    draft = await svc.transcribe_to_draft(b"RIFFWAVEBYTES", "audio/wav")
    assert draft.suggested_intake_type == "bug"
    assert draft.requires_confirmation is True
    assert draft.confidence == 0.96

    mcp_out = await transcribe_audio_for_intake(b"RIFFWAVEBYTES", "audio/wav", service=svc)
    assert mcp_out["suggested_intake_type"] == "bug"
    assert mcp_out["requires_confirmation"] is True


def test_voice_router_enforces_415_and_413() -> None:
    async def fake_asr(_data: bytes, _mime: str) -> dict[str, object]:
        return {"text": "New app idea for inventory tracker", "language": "en", "confidence": 0.9}

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_voice_intake_service] = lambda: VoiceIntakeBridgeService(
        asr_backend=fake_asr, max_bytes=16
    )
    client = TestClient(app)

    bad_mime = client.post(
        "/api/v1/voice/transcribe",
        files={"audio_file": ("bad.txt", b"hello", "text/plain")},
    )
    assert bad_mime.status_code == 415

    too_big = client.post(
        "/api/v1/voice/transcribe",
        files={"audio_file": ("big.wav", b"x" * 64, "audio/wav")},
    )
    assert too_big.status_code == 413

    ok = client.post(
        "/api/v1/voice/transcribe",
        files={"audio_file": ("ok.wav", b"RIFFDATA", "audio/wav")},
    )
    assert ok.status_code == 200
    assert ok.json()["suggested_intake_type"] == "new_app"
    assert ok.json()["requires_confirmation"] is True
