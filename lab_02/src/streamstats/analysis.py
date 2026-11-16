from datetime import datetime
from pathlib import Path

from .errors import UnsupportedFormatError
from .models import LEVELS, Event
from .parsers import parse_csv, parse_jsonl


class Statistics:
    """Статистика обработанных событий."""

    def __init__(self) -> None:
        self.total = 0
        self.skipped = 0

        self.by_level: dict[str, int] = {
            level: 0 for level in LEVELS
        }
        self.by_source: dict[str, int] = {}
        self.errors_by_source: dict[str, int] = {}

        self.first_timestamp: datetime | None = None
        self.last_timestamp: datetime | None = None

    def add(self, event: Event | None) -> None:
        """Учесть одно событие или одну пропущенную запись."""
        if event is None:
            self.skipped += 1
            return

        self.total += 1
        self.by_level[event.level] += 1

        source = event.source
        self.by_source[source] = self.by_source.get(source, 0) + 1

        if event.level in ("ERROR", "CRITICAL"):
            self.errors_by_source[source] = (
                self.errors_by_source.get(source, 0) + 1
            )

        if self.first_timestamp is None or event.timestamp < self.first_timestamp:
            self.first_timestamp = event.timestamp

        if self.last_timestamp is None or event.timestamp > self.last_timestamp:
            self.last_timestamp = event.timestamp

    def top_error_sources(self, limit: int = 5) -> list[tuple[str, int]]:
        """Вернуть источники с наибольшим количеством ошибок."""
        sorted_sources = sorted(
            self.errors_by_source.items(),
            key=lambda item: (-item[1], item[0]),
        )
        return sorted_sources[:limit]


def analyze_files(
    paths: list[str | Path],
    file_format: str,
    skip_invalid: bool = False,
) -> Statistics:
    """Объединить статистику входных файлов одного формата."""
    if file_format == "csv":
        parser = parse_csv
    elif file_format == "jsonl":
        parser = parse_jsonl
    else:
        raise UnsupportedFormatError(
            f"Неподдерживаемый формат: {file_format!r}"
        )

    stats = Statistics()

    for path in paths:
        for event in parser(path, skip_invalid=skip_invalid):
            stats.add(event)

    return stats
