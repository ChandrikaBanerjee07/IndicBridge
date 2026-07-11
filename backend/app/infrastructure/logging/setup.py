"""Application-wide logging configuration.

Supports two formats:
- "json": one structured JSON object per line — any `extra={...}` passed to a
  logger call is merged straight into that object. Meant for production,
  where log aggregators (CloudWatch, Datadog, etc.) parse JSON directly.
- "text": human-readable single-line format for local development.
"""

import json
import logging
import sys
from datetime import datetime, timezone

_RESERVED_RECORD_ATTRS = frozenset(
    logging.LogRecord(
        name="", level=0, pathname="", lineno=0, msg="", args=(), exc_info=None
    ).__dict__.keys()
) | {"message", "asctime", "taskName"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        extras = {key: value for key, value in record.__dict__.items() if key not in _RESERVED_RECORD_ATTRS}
        payload.update(extras)

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(log_level: str, log_format: str = "json") -> None:
    handler = logging.StreamHandler(stream=sys.stdout)
    if log_format == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"))

    logging.basicConfig(level=log_level.upper(), handlers=[handler], force=True)
