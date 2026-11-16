import csv
import json
import logging
from collections.abc import Iterator
from pathlib import Path

from .errors import InvalidEventError
from .models import Event, event_from_dict

logger = logging.getLogger(__name__)


def parse_jsonl_line(line: str) -> Event:
    """Разобрать одну строку JSONL и проверить событие."""
    try:
        data = json.loads(line)
    except json.JSONDecodeError as error:
        raise InvalidEventError(
            f"Некорректный JSON: {error.msg}"
        ) from error

    if not isinstance(data, dict):
        raise InvalidEventError(
            "Строка JSONL должна содержать JSON-объект"
        )

    return event_from_dict(data)


def parse_jsonl(
    path: str | Path,
    skip_invalid: bool = False,
) -> Iterator[Event | None]:
    """Читать события по одному; для пропущенных записей выдавать None."""
    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                event = parse_jsonl_line(line)
            except InvalidEventError as error:
                message = f"Файл {path}, строка {line_number}: {error}"

                if not skip_invalid:
                    raise InvalidEventError(message) from error

                logger.warning("%s", message)
                yield None
            else:
                yield event


def parse_csv(
    path: str | Path,
    skip_invalid: bool = False,
) -> Iterator[Event | None]:
    """Читать события из CSV с заголовком."""
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)

        try:
            header = reader.fieldnames
        except csv.Error as error:
            raise InvalidEventError(
                f"Файл {path}, строка {reader.line_num}: "
                f"некорректный заголовок CSV: {error}"
            ) from error

        if header is None:
            return

        required_fields = {"timestamp", "level", "source", "message"}
        missing_fields = required_fields - set(header)

        if missing_fields:
            raise InvalidEventError(
                f"Файл {path}, строка {reader.line_num}: "
                f"в заголовке отсутствуют поля {sorted(missing_fields)}"
            )

        if len(header) != len(set(header)):
            raise InvalidEventError(
                f"Файл {path}, строка {reader.line_num}: "
                "названия столбцов не должны повторяться"
            )

        while True:
            try:
                row = next(reader)

                if None in row:
                    raise InvalidEventError(
                        "В записи больше значений, чем столбцов в заголовке"
                    )

                event = event_from_dict(row)
            except StopIteration:
                return
            except (csv.Error, InvalidEventError) as error:
                message = (
                    f"Файл {path}, строка {reader.line_num}: {error}"
                )

                if not skip_invalid:
                    raise InvalidEventError(message) from error

                logger.warning("%s", message)
                yield None
            else:
                yield event
