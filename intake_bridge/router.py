"""FastAPI router and MCP helper exposing ``POST /api/v1/voice/transcribe``."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from .schemas import IntakeDraftDTO
from .service import (
    AudioPayloadTooLargeError,
    UnsupportedAudioMediaError,
    VoiceIntakeBridgeService,
)

router = APIRouter(prefix="/api/v1/voice", tags=["voice-intake"])

_DEFAULT_SERVICE = VoiceIntakeBridgeService()


def get_voice_intake_service() -> VoiceIntakeBridgeService:
    return _DEFAULT_SERVICE


@router.post("/transcribe", response_model=IntakeDraftDTO)
async def transcribe_voice_intake(
    audio_file: UploadFile = File(...),
    svc: VoiceIntakeBridgeService = Depends(get_voice_intake_service),
) -> IntakeDraftDTO:
    data = await audio_file.read()
    mime = audio_file.content_type or "application/octet-stream"
    try:
        return await svc.transcribe_to_draft(data, mime)
    except UnsupportedAudioMediaError as exc:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(exc)) from exc
    except AudioPayloadTooLargeError as exc:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc


async def transcribe_audio_for_intake(
    audio_bytes: bytes,
    mime_type: str,
    *,
    service: VoiceIntakeBridgeService | None = None,
) -> dict[str, Any]:
    """MCP-compatible helper returning identical ``IntakeDraftDTO`` JSON."""
    svc = service or get_voice_intake_service()
    return (await svc.transcribe_to_draft(audio_bytes, mime_type)).model_dump(mode="json")


__all__ = ["get_voice_intake_service", "router", "transcribe_audio_for_intake"]
