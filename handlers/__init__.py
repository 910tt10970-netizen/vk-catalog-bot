"""Регистрация обработчиков в общем labeler бота."""

from config import labeler
from handlers.catalog import catalog_labeler
from handlers.menu import menu_labeler

# Порядок важен: сначала точные команды каталога, затем меню,
# и последним — обработчик любых сообщений внутри menu_labeler.
labeler.load(catalog_labeler)
labeler.load(menu_labeler)
