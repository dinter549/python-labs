import json
import logging
import subprocess
import sys
from pathlib import Path

import pytest

from streamstats.__main__ import main

JSON_EVENT = json.dumps(
    {
        "timestamp": "2026-11-15T12:00:00+00:00",
        "level": "ERROR",
        "source": "база",
        "message": "Ошибка подключения",
    },
    ensure_ascii=False,
) + "\n"


def create_input(tmp_path: Path) -> Path:
    path = tmp_path / "events.jsonl"
    path.write_text(JSON_EVENT, encoding="utf-8")
    return path


def test_cli_stdout(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = create_input(tmp_path)

    code = main([
        "analyze",
        str(path),
        "--format",
        "jsonl",
    ])

    captured = capsys.readouterr()
    report = json.loads(captured.out)

    assert code == 0
    assert report["total_events"] == 1
    assert report["by_source"] == {"база": 1}
    assert report["top_error_sources"] == [
        {"source": "база", "count": 1}
    ]


def test_cli_output_file(tmp_path: Path) -> None:
    path = create_input(tmp_path)
    original = path.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "streamstats",
            "analyze",
            path.name,
            "--format",
            "jsonl",
            "--output",
            "report.json",
        ],
        cwd=tmp_path,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert result.stderr == ""

    output = tmp_path / "report.json"
    report = json.loads(output.read_text(encoding="utf-8"))

    assert report["total_events"] == 1
    assert report["skipped_lines"] == 0
    assert report["by_source"] == {"база": 1}
    assert path.read_bytes() == original


def test_cli_invalid_line(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = tmp_path / "broken.jsonl"
    path.write_text(JSON_EVENT + "{broken}\n", encoding="utf-8")
    output = tmp_path / "report.json"

    code = main([
        "analyze",
        str(path),
        "--format",
        "jsonl",
        "--output",
        str(output),
    ])

    assert code == 2
    assert "строка 2" in caplog.text
    assert str(path) in caplog.text
    assert not output.exists()


def test_cli_skip_invalid(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = tmp_path / "broken.jsonl"
    path.write_text(
        JSON_EVENT + "{broken}\n" + JSON_EVENT,
        encoding="utf-8",
    )

    with caplog.at_level(logging.WARNING):
        code = main([
            "analyze",
            str(path),
            "--format",
            "jsonl",
            "--skip-invalid",
        ])

    report = json.loads(capsys.readouterr().out)

    assert code == 0
    assert report["total_events"] == 2
    assert report["skipped_lines"] == 1
    assert report["by_source"] == {"база": 2}
    assert any(
        record.levelno == logging.WARNING
        and "строка 2" in record.getMessage()
        for record in caplog.records
    )


def test_cli_missing_format(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = create_input(tmp_path)

    code = main(["analyze", str(path)])

    assert code == 2
    assert "--format" in caplog.text


def test_cli_invalid_format(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = create_input(tmp_path)

    code = main([
        "analyze",
        str(path),
        "--format",
        "xml",
    ])

    assert code == 2
    assert "xml" in caplog.text


def test_cli_missing_file(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = tmp_path / "missing.jsonl"

    code = main([
        "analyze",
        str(path),
        "--format",
        "jsonl",
    ])

    assert code == 2
    assert str(path) in caplog.text


def test_cli_same_file(tmp_path: Path) -> None:
    path = create_input(tmp_path)
    original = path.read_bytes()

    code = main([
        "analyze",
        str(path),
        "--format",
        "jsonl",
        "--output",
        str(path),
    ])

    assert code == 2
    assert path.read_bytes() == original


def test_cli_help(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "streamstats", "--help"],
        cwd=tmp_path,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
    )

    assert result.returncode == 0
    assert "analyze" in result.stdout
    assert "--help" in result.stdout
    assert result.stderr == ""
