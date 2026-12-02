"""Обработчики раздела каталога: категории, услуги, прайс-лист."""

from vkbottle.bot import BotLabeler, Message
from vkbottle.dispatch.rules.base import PayloadContainsRule

from catalog import CATALOG, Catalog
from handlers.common import payload_id
from keyboards import (
    categories_keyboard,
    category_services_keyboard,
    price_keyboard,
    service_keyboard,
)

catalog_labeler = BotLabeler()

SERVICES_BUTTON = PayloadContainsRule({"cmd": "services"})
CATEGORY_BUTTON = PayloadContainsRule({"cmd": "category"})
SERVICE_BUTTON = PayloadContainsRule({"cmd": "service"})
PRICE_BUTTON = PayloadContainsRule({"cmd": "price"})


def _services_text(catalog: Catalog) -> str:
    return "\n".join(f"• {category.title}" for category in catalog.categories)


@catalog_labeler.message(SERVICES_BUTTON)
async def show_categories(message: Message) -> None:
    await message.answer(
        "Каталог услуг\n\nВыберите категорию:\n" + _services_text(CATALOG),
        keyboard=categories_keyboard(CATALOG),
    )


@catalog_labeler.message(CATEGORY_BUTTON)
async def show_category(message: Message) -> None:
    category_id = payload_id(message)
    category = CATALOG.find_category(category_id) if category_id else None
    if category is None:
        await message.answer(
            "Такой категории нет — возможно, каталог обновился.",
            keyboard=categories_keyboard(CATALOG),
        )
        return

    lines = [f"{category.title}\n", "Выберите услугу, чтобы увидеть описание и цену:"]
    for service in category.services:
        lines.append(f"• {service.title} — {service.price_text}")
    await message.answer(
        "\n".join(lines),
        keyboard=category_services_keyboard(category),
    )


@catalog_labeler.message(SERVICE_BUTTON)
async def show_service(message: Message) -> None:
    service_id = payload_id(message)
    found = CATALOG.find_service(service_id) if service_id else None
    if found is None:
        await message.answer(
            "Такой услуги нет — возможно, каталог обновился.",
            keyboard=categories_keyboard(CATALOG),
        )
        return

    category, service = found
    await message.answer(
        f"{service.title}\n\n"
        f"Категория: {category.title}\n"
        f"Стоимость: {service.price_text}\n"
        f"Срок: {service.duration}\n\n"
        f"{service.description}",
        keyboard=service_keyboard(),
    )


@catalog_labeler.message(PRICE_BUTTON)
async def show_price(message: Message) -> None:
    lines = ["Прайс-лист\n"]
    for category in CATALOG.categories:
        lines.append(category.title)
        for service in category.services:
            lines.append(f"• {service.title} — {service.price_text}")
        lines.append("")
    lines.append("Точная стоимость зависит от задачи — уточните у менеджера.")
    await message.answer("\n".join(lines), keyboard=price_keyboard())
