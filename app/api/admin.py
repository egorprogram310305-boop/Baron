"""FastAPI routes for the admin panel."""

from __future__ import annotations

from aiogram import Bot
from fastapi import APIRouter, Depends
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import (
    AdminDashboardResponse,
    BroadcastRequest,
    BroadcastResponse,
    FloatSettingRequest,
    ManualAnalysisResponse,
)
from app.config.settings import Settings, get_settings
from app.database.session import get_session
from app.repositories.users import UsersRepository
from app.services.admin import AdminService
from app.services.prediction import PredictionService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard", response_model=AdminDashboardResponse)
async def dashboard(session: AsyncSession = Depends(get_session)) -> AdminDashboardResponse:
    """Return total users and active subscriptions for administrators."""
    data = await AdminService(session).dashboard()
    return AdminDashboardResponse(
        users_count=data.users_count,
        active_subscriptions_count=data.active_subscriptions_count,
    )


@router.patch("/settings/min-odds", status_code=204)
async def update_min_odds(
    payload: FloatSettingRequest,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Update the minimum odds filter used by analysis."""
    await AdminService(session).set_min_odds(payload.value)


@router.patch("/settings/value-edge", status_code=204)
async def update_value_edge(
    payload: FloatSettingRequest,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Update the minimum value edge used by analysis."""
    await AdminService(session).set_min_value_edge(payload.value)


@router.post("/analysis/run", response_model=ManualAnalysisResponse)
async def run_manual_analysis(
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> ManualAnalysisResponse:
    """Run prediction analysis immediately."""
    created = await AdminService(session).run_manual_analysis(PredictionService(session, settings))
    return ManualAnalysisResponse(created_predictions=created)


@router.post("/broadcast", response_model=BroadcastResponse)
async def broadcast(
    payload: BroadcastRequest,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> BroadcastResponse:
    """Broadcast a Telegram message to all active users."""
    users = await UsersRepository(session).list_active_users()
    if not settings.telegram_bot_token:
        logger.warning("Telegram token is empty; broadcast accepted but not sent")
        return BroadcastResponse(recipients_count=0)

    bot = Bot(settings.telegram_bot_token)
    sent = 0
    try:
        for user in users:
            await bot.send_message(chat_id=user.telegram_id, text=payload.text)
            sent += 1
    finally:
        await bot.session.close()
    return BroadcastResponse(recipients_count=sent)
