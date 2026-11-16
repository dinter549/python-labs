from datetime import UTC, datetime

from .errors import InvalidEventError, InvalidTimestampError

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


class Event:
    """Событие из входного файла."""

    def __init__(
        self,
        timestamp: datetime,
        level: str,
        source: str,
        message: str,
    ) -> None:
        self.timestamp = timestamp
        self.level = level
        self.source = source
        self.message = message


def parse_timestamp(value: str) -> datetime:
    """Преобразовать временную метку в datetime с часовым поясом UTC."""
    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError as error:
        raise InvalidTimestampError(
            f"Поле timestamp: неверная временная метка {value!r}"
        ) from error

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=UTC)

    return timestamp.astimezone(UTC)


def event_from_dict(data: dict[str, object]) -> Event:
    """Проверить поля записи и создать событие."""
    required_fields = ("timestamp", "level", "source", "message")

    for field in required_fields:
        if field not in data:
            raise InvalidEventError(
                f"Отсутствует обязательное поле {field!r}"
            )

    timestamp = data["timestamp"]
    level = data["level"]
    source = data["source"]
    message = data["message"]

    if not isinstance(timestamp, str):
        raise InvalidTimestampError(
            "Поле timestamp должно быть строкой"
        )

    if not isinstance(level, str) or level not in LEVELS:
        raise InvalidEventError(
            f"Поле level: недопустимый уровень {level!r}"
        )

    if not isinstance(source, str) or not source.strip():
        raise InvalidEventError(
            "Поле source должно быть непустой строкой"
        )

    if not isinstance(message, str):
        raise InvalidEventError(
            "Поле message должно быть строкой"
        )

    return Event(
        timestamp=parse_timestamp(timestamp),
        level=level,
        source=source,
        message=message,
    )
