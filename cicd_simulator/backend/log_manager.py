"""
Log Manager module - uses a native Python list for real-time log viewing.
Supports dynamic appending, filtering, and searching.
"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class LogEntry:
    """A single log record."""
    message: str
    level: str = "INFO"   # INFO | WARNING | ERROR | SUCCESS
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))

    def __str__(self):
        return f"[{self.timestamp}] [{self.level}] {self.message}"


class LogManager:
    """Dynamic list of log entries with filter and search capabilities."""

    def __init__(self):
        self._logs: list[LogEntry] = []

    def append(self, message: str, level: str = "INFO"):
        entry = LogEntry(message=message, level=level)
        self._logs.append(entry)

    def get_all(self) -> list[LogEntry]:
        return list(self._logs)

    def filter_by_level(self, level: str) -> list[LogEntry]:
        return [log for log in self._logs if log.level == level]

    def search(self, keyword: str) -> list[LogEntry]:
        keyword_lower = keyword.lower()
        return [log for log in self._logs if keyword_lower in log.message.lower()]

    def clear(self):
        self._logs.clear()

    def count(self) -> int:
        return len(self._logs)
