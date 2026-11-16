class StreamStatsError(Exception):
    """Базовая ошибка программы streamstats."""


class UnsupportedFormatError(StreamStatsError):
    """Неподдерживаемый формат входных данных."""


class InvalidEventError(StreamStatsError):
    """Некорректное событие."""


class InvalidTimestampError(InvalidEventError):
    """Некорректная временная метка события."""


class CLIConfigError(StreamStatsError):
    """Некорректные параметры командной строки."""
