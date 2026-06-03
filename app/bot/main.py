"""Telegram bot entrypoint."""

from __future__ import annotations

import asyncio

from aiogram import Bot, Dispatcher
from loguru import logger

from app.bot.handlers import router
from app.config.settings import get_settings
from app.scheduler.jobs import create_scheduler


async def main() -> None:
    """Start scheduler and run Aiogram polling."""
    settings = get_settings()
    if not settings.telegram_bot_token:
        msg = "TELEGRAM_BOT_TOKEN is required to start the bot"
        raise RuntimeError(msg)

    scheduler = create_scheduler(settings)
    scheduler.start()
    bot = Bot(settings.telegram_bot_token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    logger.info("Starting Telegram bot polling")
    try:
        await dispatcher.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
