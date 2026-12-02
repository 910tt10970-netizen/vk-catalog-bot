"""Настройки бота: токен VK, контакты менеджера, общие объекты vkbottle."""

import os

from dotenv import load_dotenv
from vkbottle import API
from vkbottle.bot import BotLabeler

load_dotenv()

TOKEN = os.getenv("VK_BOT_TOKEN", "").strip()
if not TOKEN:
    raise RuntimeError(
        "Не найден токен VK. Создайте файл .env и укажите строку VK_BOT_TOKEN=..."
    )

MANAGER_URL = os.getenv("MANAGER_URL", "").strip()
MANAGER_PHONE = os.getenv("MANAGER_PHONE", "").strip()

api = API(TOKEN)

labeler = BotLabeler()
labeler.vbml_ignore_case = True
