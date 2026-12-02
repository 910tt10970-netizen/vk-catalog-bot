"""Главное меню, связь с менеджером и обработка непонятных сообщений."""

from vkbottle.bot import BotLabeler, Message
from vkbottle.dispatch.rules.base import PayloadContainsRule

from catalog import CATALOG
from config import MANAGER_PHONE, MANAGER_URL
from handlers.common import payload_of
from keyboards import main_keyboard

menu_labeler = BotLabeler()

START_TEXTS = ["начать", "start", "/start", "привет", "меню", "главное меню"]
MENU_BUTTON = PayloadContainsRule({"cmd": "menu"})
MANAGER_BUTTON = PayloadContainsRule({"cmd": "manager"})


def greeting_text() -> str:
    lines = [f"{CATALOG.company_name}", ""]
    if CATALOG.company_description:
        lines.extend([CATALOG.company_description, ""])
    lines.append("Что вас интересует? Выберите раздел на клавиатуре ниже.")
    return "\n".join(lines)


def manager_text() -> str:
    lines = ["Связаться с менеджером", ""]
    has_contact = False
    if MANAGER_URL:
        lines.append(f"Написать: {MANAGER_URL}")
        has_contact = True
    if MANAGER_PHONE:
        lines.append(f"Позвонить: {MANAGER_PHONE}")
        has_contact = True
    if has_contact:
        lines.extend(
            [
                "",
                "Ответим на вопросы, поможем выбрать услугу и рассчитаем стоимость.",
            ]
        )
    else:
        lines.append(
            "Контакт менеджера пока не настроен. Укажите MANAGER_URL "
            "и/или MANAGER_PHONE в файле .env и перезапустите бота."
        )
    return "\n".join(lines)


@menu_labeler.message(text=START_TEXTS)
async def start(message: Message) -> None:
    await message.answer(greeting_text(), keyboard=main_keyboard())


@menu_labeler.message(MENU_BUTTON)
async def to_menu(message: Message) -> None:
    await message.answer(greeting_text(), keyboard=main_keyboard())


@menu_labeler.message(MANAGER_BUTTON)
async def manager(message: Message) -> None:
    await message.answer(manager_text(), keyboard=main_keyboard())


@menu_labeler.message()
async def fallback(message: Message) -> None:
    if payload_of(message):
        text = "Эта кнопка больше не актуальна. Вот главное меню:"
    else:
        text = (
            "Я не понял сообщение. Воспользуйтесь кнопками ниже — "
            "там услуги, прайс-лист и связь с менеджером."
        )
    await message.answer(text, keyboard=main_keyboard())
