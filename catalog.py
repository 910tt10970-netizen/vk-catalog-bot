"""Загрузка и проверка каталога услуг из data/services.json.

Каталог полностью отделён от логики бота: чтобы поменять услуги, цены
или описания, достаточно отредактировать JSON-файл и перезапустить бота.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent / "data" / "services.json"

# Ограничения стандартной клавиатуры VK: до 10 рядов по 5 кнопок.
MAX_CATEGORIES = 18
MAX_SERVICES_PER_CATEGORY = 18


class CatalogError(RuntimeError):
    """Ошибка в файле каталога или в его структуре."""


def _require_text(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CatalogError(f"{where}: ожидалась непустая строка")
    return value.strip()


def _require_price(value: Any, where: str) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise CatalogError(f"{where}: цена должна быть неотрицательным целым числом или null")
    return value


def format_price(price: int | None, price_from: bool = True) -> str:
    """Форматирует цену: «от 25 000 ₽» или «по запросу»."""
    if price is None:
        return "по запросу"
    formatted = f"{price:,}".replace(",", " ")
    prefix = "от " if price_from else ""
    return f"{prefix}{formatted} ₽"


@dataclass(frozen=True)
class Service:
    id: str
    title: str
    price: int | None
    price_from: bool
    duration: str
    description: str

    @property
    def price_text(self) -> str:
        return format_price(self.price, self.price_from)


@dataclass(frozen=True)
class Category:
    id: str
    title: str
    services: tuple[Service, ...]


@dataclass(frozen=True)
class Catalog:
    company_name: str
    company_description: str
    categories: tuple[Category, ...]

    def find_service(self, service_id: str) -> tuple[Category, Service] | None:
        for category in self.categories:
            for service in category.services:
                if service.id == service_id:
                    return category, service
        return None

    def find_category(self, category_id: str) -> Category | None:
        for category in self.categories:
            if category.id == category_id:
                return category
        return None


def _parse_service(raw: Any, where: str) -> Service:
    if not isinstance(raw, dict):
        raise CatalogError(f"{where}: ожидался объект услуги")
    price_from = raw.get("price_from", True)
    if not isinstance(price_from, bool):
        raise CatalogError(f"{where}.price_from: ожидалось true или false")
    return Service(
        id=_require_text(raw.get("id"), f"{where}.id"),
        title=_require_text(raw.get("title"), f"{where}.title"),
        price=_require_price(raw.get("price"), f"{where}.price"),
        price_from=price_from,
        duration=_require_text(raw.get("duration"), f"{where}.duration"),
        description=_require_text(raw.get("description"), f"{where}.description"),
    )


def _parse_category(raw: Any, where: str) -> Category:
    if not isinstance(raw, dict):
        raise CatalogError(f"{where}: ожидался объект категории")
    raw_services = raw.get("services")
    if not isinstance(raw_services, list) or not raw_services:
        raise CatalogError(f"{where}.services: ожидался непустой список услуг")
    if len(raw_services) > MAX_SERVICES_PER_CATEGORY:
        raise CatalogError(
            f"{where}.services: не больше {MAX_SERVICES_PER_CATEGORY} услуг в категории"
        )
    services = tuple(
        _parse_service(item, f"{where}.services[{index}]")
        for index, item in enumerate(raw_services)
    )
    return Category(
        id=_require_text(raw.get("id"), f"{where}.id"),
        title=_require_text(raw.get("title"), f"{where}.title"),
        services=services,
    )


def _check_unique(ids: list[str], where: str) -> None:
    seen: set[str] = set()
    for item_id in ids:
        if item_id in seen:
            raise CatalogError(f"{where}: повторяющийся id «{item_id}»")
        seen.add(item_id)


def parse_catalog(raw: Any) -> Catalog:
    if not isinstance(raw, dict):
        raise CatalogError("Корень файла каталога должен быть объектом")

    company = raw.get("company")
    if not isinstance(company, dict):
        raise CatalogError("company: ожидался объект с названием компании")

    raw_categories = raw.get("categories")
    if not isinstance(raw_categories, list) or not raw_categories:
        raise CatalogError("categories: ожидался непустой список категорий")
    if len(raw_categories) > MAX_CATEGORIES:
        raise CatalogError(f"categories: не больше {MAX_CATEGORIES} категорий")

    categories = tuple(
        _parse_category(item, f"categories[{index}]")
        for index, item in enumerate(raw_categories)
    )
    _check_unique([category.id for category in categories], "categories[].id")
    _check_unique(
        [service.id for category in categories for service in category.services],
        "services[].id",
    )

    return Catalog(
        company_name=_require_text(company.get("name"), "company.name"),
        company_description=company.get("description", "").strip()
        if isinstance(company.get("description"), str)
        else "",
        categories=categories,
    )


def load_catalog(path: Path = DATA_PATH) -> Catalog:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise CatalogError(f"Файл каталога не найден: {path}") from error
    except OSError as error:
        raise CatalogError(f"Не удалось прочитать каталог {path}: {error}") from error

    try:
        raw = json.loads(text)
    except json.JSONDecodeError as error:
        raise CatalogError(
            f"Каталог {path} содержит некорректный JSON: {error.msg} "
            f"(строка {error.lineno}, столбец {error.colno})"
        ) from error

    return parse_catalog(raw)


CATALOG = load_catalog()
