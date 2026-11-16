import json
from pathlib import Path

from .analysis import Statistics


def build_report(stats: Statistics) -> dict[str, object]:
    """Подготовить статистику для сохранения в JSON."""
    return {
        "total_events": stats.total,
        "skipped_lines": stats.skipped,
        "by_level": dict(stats.by_level),
        "by_source": dict(stats.by_source),
        "top_error_sources": [
            {"source": source, "count": count}
            for source, count in stats.top_error_sources()
        ],
        "first_timestamp": (
            stats.first_timestamp.isoformat()
            if stats.first_timestamp is not None
            else None
        ),
        "last_timestamp": (
            stats.last_timestamp.isoformat()
            if stats.last_timestamp is not None
            else None
        ),
    }


def save_report(stats: Statistics, path: str | Path) -> None:
    """Сохранить JSON-отчёт в файл."""
    report = build_report(stats)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")
