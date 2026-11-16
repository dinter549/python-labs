import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import pytest

from streamstats.errors import InvalidEventError
from streamstats.parsers import parse_csv, parse_jsonl

JSON_EVENT = json.dumps(
    {
        "timestamp": "2026-11-15T15:30:00+03:00",
        "level": "INFO",
        "source": "приложение",
        "message": "Привет",
    },
    ensure_ascii=False,
) + "\n"

CSV_HEADER = "timestamp,level,source,message\n"
CSV_EVENT = "2026-11-15T15:30:00+03:00,INFO,приложение,Привет\n"


def test_jsonl_valid_event(tmp_path: Path) -> None:
    path = tmp_path / "events.jsonl"
    path.write_text(JSON_EVENT, encoding="utf-8")

    events = list(parse_jsonl(path))

    assert len(events) == 1
    event = events[0]
    assert event is not None
    assert event.timestamp == datetime(
        2026, 11, 15, 12, 30, tzinfo=UTC
    )
    assert event.level == "INFO"
    assert event.source == "приложение"
    assert event.message == "Привет"


def test_csv_message_with_comma(tmp_path: Path) -> None:
    path = tmp_path / "events.csv"
    path.write_text(
        CSV_HEADER
        + '2026-11-15T15:30:00+03:00,ERROR,база,"Ошибка, повторите"\n',
        encoding="utf-8",
    )

    events = list(parse_csv(path))

    assert len(events) == 1
    event = events[0]
    assert event is not None
    assert event.timestamp == datetime(
        2026, 11, 15, 12, 30, tzinfo=UTC
    )
    assert event.level == "ERROR"
    assert event.source == "база"
    assert event.message == "Ошибка, повторите"


def test_empty_files(tmp_path: Path) -> None:
    jsonl_path = tmp_path / "empty.jsonl"
    csv_path = tmp_path / "empty.csv"
    jsonl_path.write_text("", encoding="utf-8")
    csv_path.write_text("", encoding="utf-8")

    assert list(parse_jsonl(jsonl_path)) == []
    assert list(parse_csv(csv_path)) == []


def test_jsonl_error_on_line_seven(tmp_path: Path) -> None:
    path = tmp_path / "broken.jsonl"
    path.write_text(
        JSON_EVENT * 6 + "{broken}\n" + JSON_EVENT,
        encoding="utf-8",
    )

    events = parse_jsonl(path)

    for _ in range(6):
        assert next(events) is not None

    with pytest.raises(InvalidEventError, match="строка 7") as error:
        next(events)

    assert str(path) in str(error.value)


def test_jsonl_skip_invalid(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = tmp_path / "broken.jsonl"
    path.write_text(
        JSON_EVENT + "{broken}\n" + JSON_EVENT,
        encoding="utf-8",
    )

    with caplog.at_level(logging.WARNING):
        events = list(parse_jsonl(path, skip_invalid=True))

    assert len(events) == 3
    assert events[0] is not None
    assert events[1] is None
    assert events[2] is not None
    assert any(
        record.levelno == logging.WARNING
        and "строка 2" in record.getMessage()
        and str(path) in record.getMessage()
        for record in caplog.records
    )


def test_csv_stops_on_invalid_event(tmp_path: Path) -> None:
    path = tmp_path / "broken.csv"
    bad_row = "2026-11-15T15:30:00+03:00,UNKNOWN,app,Сообщение\n"
    path.write_text(
        CSV_HEADER + CSV_EVENT + bad_row + CSV_EVENT,
        encoding="utf-8",
    )

    events = parse_csv(path)
    assert next(events) is not None

    with pytest.raises(InvalidEventError, match="строка 3") as error:
        next(events)

    assert "level" in str(error.value)
    assert str(path) in str(error.value)


def test_csv_skip_invalid(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = tmp_path / "broken.csv"
    bad_row = "2026-11-15T15:30:00+03:00,UNKNOWN,app,Сообщение\n"
    path.write_text(
        CSV_HEADER + CSV_EVENT + bad_row + CSV_EVENT,
        encoding="utf-8",
    )

    with caplog.at_level(logging.WARNING):
        events = list(parse_csv(path, skip_invalid=True))

    assert len(events) == 3
    assert events[0] is not None
    assert events[1] is None
    assert events[2] is not None
    assert any(
        record.levelno == logging.WARNING
        and "строка 3" in record.getMessage()
        and str(path) in record.getMessage()
        for record in caplog.records
    )


def test_invalid_date_has_field_and_line(tmp_path: Path) -> None:
    path = tmp_path / "bad_date.jsonl"
    data = json.loads(JSON_EVENT)
    data["timestamp"] = "не дата"
    path.write_text(
        JSON_EVENT + json.dumps(data, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(InvalidEventError, match="timestamp") as error:
        list(parse_jsonl(path))

    assert "строка 2" in str(error.value)
    assert str(path) in str(error.value)


def test_csv_missing_header_field(tmp_path: Path) -> None:
    path = tmp_path / "missing_header.csv"
    path.write_text(
        "timestamp,level,source\n",
        encoding="utf-8",
    )

    with pytest.raises(InvalidEventError, match="message"):
        list(parse_csv(path))


def test_csv_duplicate_header(tmp_path: Path) -> None:
    path = tmp_path / "duplicate_header.csv"
    path.write_text(
        "timestamp,level,source,message,source\n",
        encoding="utf-8",
    )

    with pytest.raises(InvalidEventError, match="повторяться"):
        list(parse_csv(path))
