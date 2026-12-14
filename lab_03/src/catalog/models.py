from dataclasses import dataclass

from catalog.exceptions import InvalidItemError


@dataclass(frozen=True)
class MediaItem:
    item_id: str
    name: str
    category: str
    year: int
    duration: int
    genre: str

    def __post_init__(self) -> None:
        for value in (self.item_id, self.name, self.category, self.genre):
            if not isinstance(value, str) or not value.strip():
                raise InvalidItemError("Текстовые поля должны быть непустыми строками")

        if type(self.year) is not int or self.year <= 0:
            raise InvalidItemError("Год должен быть положительным целым числом")

        if type(self.duration) is not int or self.duration <= 0:
            raise InvalidItemError("Продолжительность должна быть положительным целым числом")
