"""Canonical ``IntakeDraftDTO`` returned by voice transcription before human confirmation."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

IntakeType = Literal["general_pm", "bug", "enhancement", "new_app"]


class IntakeDraftDTO(BaseModel):
    transcript: str = Field(..., min_length=1)
    language: str = "en"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    suggested_intake_type: IntakeType = "general_pm"
    suggested_title: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    requires_confirmation: Literal[True] = True


__all__ = ["IntakeDraftDTO", "IntakeType"]
