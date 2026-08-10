"""Application logging configuration.

Uses stdlib logging with a structured (key=value) formatter so log lines
are easy to grep locally and easy to parse if piped into a log aggregator
later. Never configure this to log request/response bodies wholesale,
since that could leak passwords/API keys/PII (Section 12).
"""
from __future__ import annotations

import logging
import sys


class KeyValueFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        base = (
            f'time="{self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z")}" '
            f'level={record.levelname} logger={record.name} message="{record.getMessage()}"'
        )
        extra_fields = getattr(record, "extra_fields", None)
        if extra_fields:
            extras = " ".join(f'{k}="{v}"' for k, v in extra_fields.items())
            base = f"{base} {extras}"
        if record.exc_info:
            base += "\n" + self.formatException(record.exc_info)
        return base


def configure_logging(log_level: str = "INFO") -> None:
    root = logging.getLogger()
    root.setLevel(log_level.upper())

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(KeyValueFormatter())

    # Avoid duplicate handlers on reload (uvicorn --reload re-imports modules).
    root.handlers.clear()
    root.addHandler(handler)

    # Quiet down noisy third-party loggers unless explicitly debugging.
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
