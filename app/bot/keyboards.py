"""Telegram reply keyboards."""

from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Return the main user menu keyboard."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Получить прогноз"), KeyboardButton(text="Статистика")],
            [KeyboardButton(text="Подписка"), KeyboardButton(text="Профиль")],
        ],
        resize_keyboard=True,
    )
