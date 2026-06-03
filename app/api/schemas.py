"""Pydantic schemas for the admin API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AdminDashboardResponse(BaseModel):
    """Admin dashboard counters."""

    users_count: int
    active_subscriptions_count: int


class FloatSettingRequest(BaseModel):
    """Request body for a positive floating-point setting."""

    value: float = Field(gt=0)


class ManualAnalysisResponse(BaseModel):
    """Response returned after manual prediction analysis."""

    created_predictions: int


class BroadcastRequest(BaseModel):
    """Text message to broadcast to all active bot users."""

    text: str = Field(min_length=1, max_length=4096)


class BroadcastResponse(BaseModel):
    """Broadcast acceptance response."""

    recipients_count: int
