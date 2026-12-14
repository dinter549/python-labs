import json
from dataclasses import asdict
from pathlib import Path

from catalog.catalog import Catalog
from catalog.exceptions import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidItemError,
    UnsupportedVersionError,
)
from catalog.models import MediaItem

FORMAT_VERSION = 1


def save_catalog(catalog: Catalog, path: str | Path) -> None:
    data = {
        "format_version": FORMAT_VERSION,
        "items": [asdict(item) for item in catalog],
    }

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def load_catalog(catalog: Catalog, path: str | Path) -> None:
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except ValueError as error:
        raise CorruptedFileError("Не удалось прочитать JSON") from error

    if not isinstance(data, dict) or type(data.get("format_version")) is not int:
        raise CorruptedFileError("Некорректная версия формата")

    if data["format_version"] != FORMAT_VERSION:
        raise UnsupportedVersionError("Версия формата не поддерживается")

    if not isinstance(data.get("items"), list):
        raise CorruptedFileError("Поле items должно содержать список")

    try:
        items = [MediaItem(**row) for row in data["items"]]
        catalog.replace_all(items)
    except (TypeError, InvalidItemError, DuplicateIdError) as error:
        raise CorruptedFileError("Некорректные данные в каталоге") from error
