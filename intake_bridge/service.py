"""Bounded audio validation & ASR-to-IntakeDraftDTO bridge service."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from .schemas import IntakeDraftDTO, IntakeType

ALLOWED_AUDIO_MIMES: frozenset[str] = frozenset(
    {
        "audio/wav",
        "audio/x-wav",
        "audio/webm",
        "audio/mpeg",
        "audio/mp3",
        "audio/ogg",
    }
)
MAX_AUDIO_BYTES: int = 10 * 1024 * 1024  # 10 MiB

AsrBackendFn = Callable[[bytes, str], Awaitable[dict[str, Any]]]


class UnsupportedAudioMediaError(ValueError):
    """Raised when uploaded file MIME type is not on the audio allow-list (HTTP 415)."""


class AudioPayloadTooLargeError(ValueError):
    """Raised when uploaded audio exceeds ``MAX_AUDIO_BYTES`` (HTTP 413)."""


def _classify_intake_type(transcript: str) -> IntakeType:
    low = transcript.lower()
    if any(w in low for w in ("new app", "new project", "scaffold")):
        return "new_app"
    if any(w in low for w in ("bug", "broken", "crash", "error", "fix")):
        return "bug"
    if any(w in low for w in ("enhance", "feature", "improve", "upgrade")):
        return "enhancement"
    return "general_pm"


class VoiceIntakeBridgeService:
    """Validates bounded audio uploads and converts ASR output into ``IntakeDraftDTO``."""

    def __init__(
        self,
        asr_backend: AsrBackendFn | None = None,
        *,
        max_bytes: int = MAX_AUDIO_BYTES,
    ) -> None:
        self._asr_backend = asr_backend
        self._max_bytes = max_bytes

    async def transcribe_to_draft(self, audio_bytes: bytes, mime_type: str) -> IntakeDraftDTO:
        normalized_mime = mime_type.split(";", 1)[0].strip().lower()
        if normalized_mime not in ALLOWED_AUDIO_MIMES:
            raise UnsupportedAudioMediaError(
                f"Unsupported audio MIME type '{normalized_mime}'. Allowed: {sorted(ALLOWED_AUDIO_MIMES)}"
            )
        if len(audio_bytes) > self._max_bytes:
            raise AudioPayloadTooLargeError(
                f"Audio payload {len(audio_bytes)} bytes exceeds limit {self._max_bytes} bytes."
            )
        if len(audio_bytes) == 0:
            raise UnsupportedAudioMediaError("Audio payload is empty.")
        if self._asr_backend is None:
            raise RuntimeError("ASR backend is not configured.")
        raw = await self._asr_backend(audio_bytes, normalized_mime)
        transcript = str(raw.get("text") or raw.get("transcript") or "").strip()
        if not transcript:
            raise RuntimeError("ASR backend returned empty transcript.")
        suggested_title = transcript.splitlines()[0][:120]
        return IntakeDraftDTO(
            transcript=transcript,
            language=str(raw.get("language") or "en"),
            confidence=float(raw.get("confidence", 1.0)),
            suggested_intake_type=_classify_intake_type(transcript),
            suggested_title=suggested_title,
            description=transcript,
            requires_confirmation=True,
        )


__all__ = [
    "ALLOWED_AUDIO_MIMES",
    "AudioPayloadTooLargeError",
    "MAX_AUDIO_BYTES",
    "UnsupportedAudioMediaError",
    "VoiceIntakeBridgeService",
]
