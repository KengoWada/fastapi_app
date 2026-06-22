import logging
from logging.handlers import RotatingFileHandler
from typing import TYPE_CHECKING

import structlog
from opentelemetry import trace
from structlog.processors import CallsiteParameter, CallsiteParameterAdder
from structlog.stdlib import ProcessorFormatter

if TYPE_CHECKING:
    from structlog.types import EventDict, Processor

    from settings.logger import FileLoggerSettings


CALLSITE_ADDER = CallsiteParameterAdder(
    [
        CallsiteParameter.FILENAME,
        CallsiteParameter.LINENO,
        CallsiteParameter.FUNC_NAME,
    ],
    additional_ignores=["logger.logger"],
)


def add_open_telemetry_spans(_, __, event_dict: "EventDict") -> "EventDict":
    span = trace.get_current_span()
    if not span.is_recording():
        event_dict["span"] = None
        return event_dict

    ctx = span.get_span_context()
    parent = getattr(span, "parent", None)

    event_dict["span"] = {
        "span_id": format(ctx.span_id, "016x"),
        "trace_id": format(ctx.trace_id, "032x"),
        "parent_span_id": None if not parent else format(parent.span_id, "016x"),
    }

    return event_dict


def drop_color_message_key(_, __, event_dict: "EventDict") -> "EventDict":
    """
    Uvicorn logs the message a second time in the extra `color_message`, but we don't
    need it. This processor drops the key from the event dict if it exists.
    """
    event_dict.pop("color_message", None)
    return event_dict


def add_callsite_for_warning_and_above(_, __, event_dict: "EventDict") -> "EventDict":
    """
    Add callsite details only when the level is WARNING or higher.
    """
    level = str(event_dict.get("level", "")).lower()
    if level in {"warning", "error", "critical", "exception"}:
        return CALLSITE_ADDER(_, __, event_dict)
    return event_dict


def get_processors() -> list["Processor"]:
    """Return the list of processors to be used in structlog configuration."""

    return [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        add_callsite_for_warning_and_above,
        add_open_telemetry_spans,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.stdlib.ExtraAdder(),
        drop_color_message_key,
        structlog.processors.StackInfoRenderer(),
    ]


def create_formatter(
    serialize: bool, pre_chain: list["Processor"]
) -> "ProcessorFormatter":
    """Create a ProcessorFormatter with the appropriate renderer based on the serialize flag."""

    timestamp_processor = (
        structlog.processors.TimeStamper(fmt="iso")
        if serialize
        else structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S %Z", utc=False)
    )

    if serialize:
        renderer = structlog.processors.JSONRenderer()
        formatter_pre_chain = [
            *pre_chain,
            structlog.processors.format_exc_info,
        ]

    else:
        renderer = structlog.dev.ConsoleRenderer()
        formatter_pre_chain = pre_chain

    return structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=formatter_pre_chain,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            timestamp_processor,
            renderer,
        ],
    )


def create_file_handler(
    file_logger_settings: "FileLoggerSettings",
    formatter: "ProcessorFormatter",
    fallback_level: str = "INFO",
) -> logging.Handler:
    """Create a RotatingFileHandler based on the provided file logger settings.

    Args:
        file_logger_settings: File logger configuration.
        formatter: ProcessorFormatter to use for the handler.
        fallback_level: Level to use if file_logger_settings.level is None. Defaults to "INFO".
    """

    file_handler = RotatingFileHandler(
        filename=file_logger_settings.log_file,
        maxBytes=file_logger_settings.max_bytes,
        backupCount=file_logger_settings.backup_count,
        encoding="utf-8",
        delay=True,  # Delay file creation until the first log message is emitted
        errors="replace",  # Handle encoding errors gracefully by replacing problematic characters
    )

    file_handler.setFormatter(formatter)
    file_level = file_logger_settings.level or fallback_level
    file_handler.setLevel(file_level)

    return file_handler
