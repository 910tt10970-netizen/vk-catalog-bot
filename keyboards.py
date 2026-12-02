"""Клавиатуры бота. Все кнопки передают payload с командой навигации."""

from vkbottle import Keyboard, KeyboardButtonColor, Text

from catalog import Catalog, Category, Service

# Ограничение VK на длину текста кнопки.
BUTTON_LIMIT = 40


def _fit(text: str) -> str:
    if len(text) <= BUTTON_LIMIT:
        return text
    return text[: BUTTON_LIMIT - 1] + "…"


def _button(keyboard: Keyboard, title: str, cmd: str, *, color, **extra) -> None:
    payload = {"cmd": cmd, **extra}
    keyboard.add(Text(_fit(title), payload), color=color)


def main_keyboard() -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    _button(keyboard, "Услуги", "services", color=KeyboardButtonColor.PRIMARY)
    _button(keyboard, "Прайс-лист", "price", color=KeyboardButtonColor.PRIMARY)
    keyboard.row()
    _button(
        keyboard,
        "Связаться с менеджером",
        "manager",
        color=KeyboardButtonColor.POSITIVE,
    )
    return keyboard.get_json()


def categories_keyboard(catalog: Catalog) -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    for index, category in enumerate(catalog.categories):
        if index and index % 2 == 0:
            keyboard.row()
        _button(
            keyboard,
            category.title,
            "category",
            color=KeyboardButtonColor.PRIMARY,
            id=category.id,
        )
    keyboard.row()
    _button(keyboard, "Прайс-лист", "price", color=KeyboardButtonColor.SECONDARY)
    _button(keyboard, "В главное меню", "menu", color=KeyboardButtonColor.SECONDARY)
    return keyboard.get_json()


def category_services_keyboard(category: Category) -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    for index, service in enumerate(category.services):
        if index and index % 2 == 0:
            keyboard.row()
        _button(
            keyboard,
            service.title,
            "service",
            color=KeyboardButtonColor.PRIMARY,
            id=service.id,
        )
    keyboard.row()
    _button(keyboard, "К услугам", "services", color=KeyboardButtonColor.SECONDARY)
    _button(keyboard, "В главное меню", "menu", color=KeyboardButtonColor.SECONDARY)
    return keyboard.get_json()


def service_keyboard() -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    _button(
        keyboard,
        "Связаться с менеджером",
        "manager",
        color=KeyboardButtonColor.POSITIVE,
    )
    keyboard.row()
    _button(keyboard, "К услугам", "services", color=KeyboardButtonColor.SECONDARY)
    _button(keyboard, "В главное меню", "menu", color=KeyboardButtonColor.SECONDARY)
    return keyboard.get_json()


def price_keyboard() -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    _button(keyboard, "Услуги", "services", color=KeyboardButtonColor.PRIMARY)
    _button(keyboard, "В главное меню", "menu", color=KeyboardButtonColor.SECONDARY)
    return keyboard.get_json()
