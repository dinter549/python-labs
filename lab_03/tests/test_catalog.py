import json
from dataclasses import asdict, replace

import pytest

from catalog.catalog import Catalog
from catalog.exceptions import (
    CorruptedFileError, DuplicateIdError, InvalidItemError,
    ItemNotFoundError, UnsupportedVersionError,
)
from catalog.models import MediaItem
from catalog.storage import load_catalog, save_catalog

a = MediaItem("2", "Начало", "Фильм", 2010, 148, "Фантастика")
b = MediaItem("1", "Шерлок", "Сериал", 2010, 90, "Детектив")


def test_valid_item():
    assert a.name == "Начало"
    assert a.duration == 148


@pytest.mark.parametrize("changes", [
    {"name": "  "}, {"item_id": ""}, {"year": 0}, {"duration": -1},
])
def test_invalid_item(changes):
    with pytest.raises(InvalidItemError):
        replace(a, **changes)


def test_operations():
    c = Catalog()
    with pytest.raises(InvalidItemError):
        c.add("Фильм")  # type: ignore[arg-type]
    c.add(a)
    assert c.get("2") == a
    assert "2" in c and len(c) == 1

    with pytest.raises(DuplicateIdError):
        c.add(replace(b, item_id="2"))

    assert c.remove("2") == a
    assert "2" not in c and len(c) == 0

    with pytest.raises(ItemNotFoundError):
        c.remove("2")


def test_search_and_order():
    c = Catalog()
    c.add(a)
    c.add(b)
    assert c.find_by_category("Фильм") == [a]
    assert c.find_by_name("нАч") == [a]

    c.find_by_category("Фильм").clear()
    c.find_by_name("нАч").clear()

    assert list(c) == list(c) == [a, b]


def test_round_trip(tmp_path):
    path = tmp_path / "media.json"
    c = Catalog()
    c.add(a)
    c.add(b)

    save_catalog(c, path)

    loaded = Catalog()
    load_catalog(loaded, path)

    assert list(loaded) == [a, b]


@pytest.mark.parametrize("text, error", [
    ("{", CorruptedFileError),
    ("{}", CorruptedFileError),
    ('{"format_version": 1, "items": {}}', CorruptedFileError),
    ('{"format_version": 99, "items": []}', UnsupportedVersionError),
])
def test_bad_file(tmp_path, text, error):
    path = tmp_path / "bad.json"
    path.write_text(text, encoding="utf-8")

    with pytest.raises(error):
        load_catalog(Catalog(), path)


@pytest.mark.parametrize("change", [{"duration": -1}, {"item_id": "1"}])
def test_atomic_load(tmp_path, change):
    c = Catalog()
    c.add(a)

    path = tmp_path / "partial.json"
    broken = {**asdict(a), **change}
    last = asdict(replace(a, item_id="3"))

    data = {"format_version": 1, "items": [asdict(b), broken, last]}
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(c, path)

    assert list(c) == [a]
