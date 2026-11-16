import csv
import json
from pathlib import Path

import pytest

from streamstats.analysis import Statistics, analyze_files
from streamstats.errors import UnsupportedFormatError
from streamstats.models import Event, parse_timestamp
from streamstats.report import build_report, save_report


def make_event(
    level: str,
    source: str,
    timestamp: str = "2026-11-15T12:00:00+00:00",
) -> Event:
    return Event(
        timestamp=parse_timestamp(timestamp),
        level=level,
        source=source,
        message="Тестовое сообщение",
    )


def test_statistics_counts_and_time_bounds() -> None:
    stats = Statistics()

    stats.add(make_event("ERROR", "database", "2026-11-15T12:30:00+00:00"))
    stats.add(make_event("CRITICAL", "database", "2026-11-15T11:00:00+00:00"))
    stats.add(make_event("INFO", "app", "2026-11-15T14:00:00+00:00"))
    stats.add(make_event("WARNING", "app", "2026-11-15T13:00:00+00:00"))
    stats.add(None)

    assert stats.total == 4
    assert stats.skipped == 1
    assert stats.by_level == {
        "DEBUG": 0,
        "INFO": 1,
        "WARNING": 1,
        "ERROR": 1,
        "CRITICAL": 1,
    }
    assert stats.by_source == {"database": 2, "app": 2}
    assert stats.errors_by_source == {"database": 2}
    assert stats.first_timestamp == parse_timestamp(
        "2026-11-15T11:00:00+00:00"
    )
    assert stats.last_timestamp == parse_timestamp(
        "2026-11-15T14:00:00+00:00"
    )


def test_top_five() -> None:
    stats = Statistics()

    for source in ["z", "f", "e", "d", "c", "b", "a"]:
        stats.add(make_event("ERROR", source))

    stats.add(make_event("CRITICAL", "z"))
    stats.add(make_event("INFO", "app"))

    assert stats.top_error_sources() == [
        ("z", 2),
        ("a", 1),
        ("b", 1),
        ("c", 1),
        ("d", 1),
    ]
    assert stats.top_error_sources(limit=2) == [
        ("z", 2),
        ("a", 1),
    ]


def test_multiple_files_with_skipped_record(tmp_path: Path) -> None:
    paths = []

    for source in ["app", "database"]:
        path = tmp_path / f"{source}.jsonl"
        data = {
            "timestamp": "2026-11-15T12:00:00+00:00",
            "level": "ERROR",
            "source": source,
            "message": "Ошибка",
        }
        text = json.dumps(data, ensure_ascii=False) + "\n"

        if source == "database":
            text = "{broken}\n" + text

        path.write_text(text, encoding="utf-8")
        paths.append(path)

    stats = analyze_files(paths, "jsonl", skip_invalid=True)

    assert stats.total == 2
    assert stats.skipped == 1
    assert stats.by_level["ERROR"] == 2
    assert stats.by_source == {"app": 1, "database": 1}
    assert stats.top_error_sources() == [
        ("app", 1),
        ("database", 1),
    ]


def test_csv_and_jsonl_produce_equal_reports(tmp_path: Path) -> None:
    data = {
        "timestamp": "2026-11-15T15:30:00+03:00",
        "level": "ERROR",
        "source": "база",
        "message": "Ошибка, повторите",
    }

    jsonl_path = tmp_path / "events.jsonl"
    jsonl_path.write_text(
        json.dumps(data, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    csv_path = tmp_path / "events.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(data))
        writer.writeheader()
        writer.writerow(data)

    jsonl_stats = analyze_files([jsonl_path], "jsonl")
    csv_stats = analyze_files([csv_path], "csv")

    assert build_report(jsonl_stats) == build_report(csv_stats)


def test_unsupported_format() -> None:
    with pytest.raises(UnsupportedFormatError, match="xml"):
        analyze_files([], "xml")


def test_empty_files_produce_zero_report(tmp_path: Path) -> None:
    expected = {
        "total_events": 0,
        "skipped_lines": 0,
        "by_level": {
            "DEBUG": 0,
            "INFO": 0,
            "WARNING": 0,
            "ERROR": 0,
            "CRITICAL": 0,
        },
        "by_source": {},
        "top_error_sources": [],
        "first_timestamp": None,
        "last_timestamp": None,
    }

    for file_format in ["csv", "jsonl"]:
        path = tmp_path / f"empty.{file_format}"
        path.write_text("", encoding="utf-8")

        stats = analyze_files([path], file_format)
        output = tmp_path / f"report_{file_format}.json"
        save_report(stats, output)

        saved = json.loads(output.read_text(encoding="utf-8"))
        assert saved == expected


def test_report_unicode(tmp_path: Path) -> None:
    stats = Statistics()
    stats.add(make_event("ERROR", "база"))
    stats.add(None)

    output = tmp_path / "report.json"
    save_report(stats, output)

    text = output.read_text(encoding="utf-8")
    saved = json.loads(text)

    assert "база" in text
    assert saved == {
        "total_events": 1,
        "skipped_lines": 1,
        "by_level": {
            "DEBUG": 0,
            "INFO": 0,
            "WARNING": 0,
            "ERROR": 1,
            "CRITICAL": 0,
        },
        "by_source": {"база": 1},
        "top_error_sources": [{"source": "база", "count": 1}],
        "first_timestamp": "2026-11-15T12:00:00+00:00",
        "last_timestamp": "2026-11-15T12:00:00+00:00",
    }
