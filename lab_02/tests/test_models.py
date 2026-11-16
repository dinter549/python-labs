from datetime import UTC, datetime

import pytest

from streamstats.errors import InvalidEventError, InvalidTimestampError
from streamstats.models import event_from_dict, parse_timestamp


def make_event_data() -> dict[str, object]:
    return {
        "timestamp": "2026-11-15T15:30:00+03:00",
        "level": "ERROR",
        "source": "база",
        "message": "Ошибка подключения",
    }


def test_valid_event() -> None:
    event = event_from_dict(make_event_data())

    assert event.timestamp == datetime(
        2026, 11, 15, 12, 30, tzinfo=UTC
    )
    assert event.level == "ERROR"
    assert event.source == "база"
    assert event.message == "Ошибка подключения"


def test_timestamp_without_timezone() -> None:
    timestamp = parse_timestamp("2026-11-15T12:30:00")

    assert timestamp == datetime(
        2026, 11, 15, 12, 30, tzinfo=UTC
    )


def test_invalid_timestamp() -> None:
    data = make_event_data()
    data["timestamp"] = "2026-99-15T12:30:00"

    with pytest.raises(InvalidTimestampError, match="timestamp"):
        event_from_dict(data)


def test_missing_field() -> None:
    data = make_event_data()
    del data["source"]

    with pytest.raises(InvalidEventError, match="source"):
        event_from_dict(data)


def test_invalid_level() -> None:
    data = make_event_data()
    data["level"] = "UNKNOWN"

    with pytest.raises(InvalidEventError, match="level"):
        event_from_dict(data)


def test_blank_source() -> None:
    data = make_event_data()
    data["source"] = "   "

    with pytest.raises(InvalidEventError, match="source"):
        event_from_dict(data)


def test_message_must_be_string() -> None:
    data = make_event_data()
    data["message"] = 123

    with pytest.raises(InvalidEventError, match="message"):
        event_from_dict(data)


def test_timestamp_must_be_string() -> None:
    data = make_event_data()
    data["timestamp"] = 123

    with pytest.raises(InvalidTimestampError, match="timestamp"):
        event_from_dict(data)


def test_empty_message_is_allowed() -> None:
    data = make_event_data()
    data["message"] = ""

    event = event_from_dict(data)

    assert event.message == ""
