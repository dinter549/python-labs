import argparse
import json
import logging
from pathlib import Path

from .analysis import analyze_files
from .errors import CLIConfigError, StreamStatsError
from .report import build_report, save_report

logger = logging.getLogger(__name__)

class ArgumentParser(argparse.ArgumentParser):
    """Парсер аргументов с собственным типом ошибки."""

    def error(self, message: str) -> None:
        raise CLIConfigError(message)


def build_parser() -> argparse.ArgumentParser:
    """Настроить аргументы командной строки."""
    parser = ArgumentParser(
        description="Потоковый анализатор событий CSV и JSONL",
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    analyze = commands.add_parser(
        "analyze",
        help="Проанализировать файлы и сформировать отчёт",
    )

    analyze.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="Пути к входным файлам",
    )

    analyze.add_argument(
        "--format",
        dest="file_format",
        required=True,
        choices=("csv", "jsonl"),
        help="Формат входных файлов",
    )

    analyze.add_argument(
        "--output",
        type=Path,
        help="Путь к JSON-отчёту; без параметра отчёт выводится в терминал",
    )

    analyze.add_argument(
        "--skip-invalid",
        action="store_true",
        help="Пропускать некорректные записи с предупреждением",
    )

    return parser


def check_output_path(inputs: list[Path], output: Path) -> None:
    """Запретить запись отчёта поверх любого входного файла."""
    for input_path in inputs:
        if output.exists() and input_path.exists() and output.samefile(input_path):
            raise CLIConfigError(
                "Выходной файл не должен совпадать с входным"
            )


def main(argv: list[str] | None = None) -> int:
    """Запустить CLI и вернуть код завершения."""
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    try:
        parser = build_parser()
        args = parser.parse_args(argv)

        if args.output is not None:
            check_output_path(args.inputs, args.output)

        stats = analyze_files(
            paths=args.inputs,
            file_format=args.file_format,
            skip_invalid=args.skip_invalid,
        )

        if args.output is None:
            print(
                json.dumps(
                    build_report(stats),
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            save_report(stats, args.output)

    except (StreamStatsError, OSError, UnicodeError) as error:
        logger.error("%s", error)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
