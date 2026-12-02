"""Точка входа: запуск VK-бота с каталогом услуг."""

import logging

from vkbottle import Bot, ErrorHandler
from vkbottle.exception_factory import VKAPIError

import handlers  # noqa: F401 — регистрирует обработчики
from catalog import CATALOG
from config import api, labeler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("vk-catalog-bot")

error_handler = ErrorHandler()


@error_handler.register_error_handler(VKAPIError)
async def on_vk_error(error: VKAPIError) -> None:
    logger.error("Ошибка VK API %s: %s", error.code, error.error_msg)


@error_handler.register_undefined_error_handler
async def on_unexpected_error(error: Exception) -> None:
    logger.exception("Непредвиденная ошибка: %s", error)


bot = Bot(api=api, labeler=labeler, error_handler=error_handler)


def main() -> None:
    services_count = sum(len(category.services) for category in CATALOG.categories)
    logger.info(
        "Каталог «%s»: %s категорий, %s услуг",
        CATALOG.company_name,
        len(CATALOG.categories),
        services_count,
    )
    logger.info("Запуск Long Poll. Остановить бота: Ctrl+C")
    bot.run()


if __name__ == "__main__":
    main()
