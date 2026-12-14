from catalog.exceptions import DuplicateIdError, InvalidItemError, ItemNotFoundError
from catalog.models import MediaItem
from collections.abc import Iterator


class Catalog:
    def __init__(self) -> None:
        self._items: dict[str, MediaItem] = {}

    def add(self, item: MediaItem) -> None:
        if not isinstance(item, MediaItem):
            raise InvalidItemError("В каталог можно добавить только объект MediaItem")

        if item.item_id in self._items:
            raise DuplicateIdError(f"Объект с ID {item.item_id} уже существует")

        self._items[item.item_id] = item

    def get(self, item_id: str) -> MediaItem:
        if item_id not in self._items:
            raise ItemNotFoundError(f"Объект с ID {item_id} не найден")

        return self._items[item_id]

    def remove(self, item_id: str) -> MediaItem:
        item = self.get(item_id)
        del self._items[item_id]
        return item

    def find_by_category(self, category: str) -> list[MediaItem]:
        return [item for item in self if item.category == category]

    def find_by_name(self, query: str) -> list[MediaItem]:
        query = query.lower()
        return [item for item in self if query in item.name.lower()]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[MediaItem]:
        return iter(self._items.values())

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items

    def replace_all(self, items: list[MediaItem]) -> None:
        new_catalog = Catalog()

        for item in items:
            new_catalog.add(item)

        self._items = new_catalog._items
