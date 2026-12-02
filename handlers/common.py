"""Вспомогательные функции для обработчиков."""

from __future__ import annotations

from typing import Any

from vkbottle.bot import Message


def payload_of(message: Message) -> dict[str, Any]:
    """Возвращает payload кнопки в виде словаря (или пустой словарь)."""
    try:
        payload = message.get_payload_json()
    except (TypeError, ValueError):
        return {}
    return payload if isinstance(payload, dict) else {}


def payload_id(message: Message) -> str | None:
    value = payload_of(message).get("id")
    return value if isinstance(value, str) and value else None
