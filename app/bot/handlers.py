"""Aiogram bot command and menu handlers."""

from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from app.bot.formatters import format_prediction, format_stats
from app.bot.keyboards import main_menu_keyboard
from app.config.settings import get_settings
from app.database.session import async_session_factory
from app.repositories.predictions import PredictionsRepository
from app.repositories.users import UsersRepository
from app.services.prediction import PredictionService
from app.services.stats import StatisticsService

router = Router()


@router.message(Command("start"))
async def start(message: Message) -> None:
    """Register the Telegram user and show the main menu."""
    settings = get_settings()
    telegram_user = message.from_user
    if telegram_user is not None:
        async with async_session_factory() as session:
            await UsersRepository(session).upsert_telegram_user(
                telegram_id=telegram_user.id,
                username=telegram_user.username,
                first_name=telegram_user.first_name,
                last_name=telegram_user.last_name,
                is_admin=telegram_user.id in settings.admin_telegram_ids,
            )
            await session.commit()
    await message.answer(
        "Добро пожаловать в Baron's Verdict 2.0 — бот для поиска value-ставок.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(Command("help"))
async def help_command(message: Message) -> None:
    """Show bot help."""
    await message.answer(
        "/start — регистрация и меню\n"
        "/profile — профиль\n"
        "/predictions — последние прогнозы\n"
        "/stats — статистика\n"
        "/help — помощь"
    )


@router.message(Command("profile"))
@router.message(F.text == "Профиль")
async def profile(message: Message) -> None:
    """Show user profile information."""
    user = message.from_user
    if user is None:
        await message.answer("Не удалось определить пользователя.")
        return
    await message.answer(f"👤 Профиль\nTelegram ID: {user.id}\nUsername: @{user.username or '—'}")


@router.message(Command("predictions"))
@router.message(F.text == "Получить прогноз")
async def predictions(message: Message) -> None:
    """Show latest value betting predictions."""
    async with async_session_factory() as session:
        latest = await PredictionsRepository(session).list_latest(limit=5)
    if not latest:
        await message.answer("Пока нет подходящих value-прогнозов.")
        return
    await message.answer("\n\n".join(format_prediction(prediction) for prediction in latest))


@router.message(Command("stats"))
@router.message(F.text == "Статистика")
async def stats(message: Message) -> None:
    """Show settled prediction performance."""
    settings = get_settings()
    async with async_session_factory() as session:
        performance = await StatisticsService(session, settings.stats_unit_stake).calculate_performance()
    await message.answer(format_stats(performance))


@router.message(F.text == "Подписка")
async def subscription(message: Message) -> None:
    """Show subscription placeholder information."""
    await message.answer("💳 Подписка: управление тарифами будет подключено в админ-панели.")


@router.message(Command("admin_analyze"))
async def admin_analyze(message: Message) -> None:
    """Allow Telegram admins to run analysis manually."""
    settings = get_settings()
    if message.from_user is None or message.from_user.id not in settings.admin_telegram_ids:
        await message.answer("Команда доступна только администратору.")
        return
    async with async_session_factory() as session:
        created = await PredictionService(session, settings).analyze_upcoming_matches()
    await message.answer(f"Анализ завершен. Новых прогнозов: {created}")
