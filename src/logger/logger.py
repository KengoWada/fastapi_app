import logging
import sys
from typing import TYPE_CHECKING

import structlog
from opentelemetry._logs import get_logger_provider
from opentelemetry.sdk._logs import LoggingHandler

from ._utils import create_file_handler, create_formatter, get_processors

if TYPE_CHECKING:
    from settings.logger import LoggerSettings


def setup_logger(logger_settings: "LoggerSettings") -> None:
    """Set up the logger with the specified configuration."""

    processors = get_processors()
    structlog.configure(
        processors=processors
        + [structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    console_serialize = logger_settings.console.serialize
    file_enabled = logger_settings.file.enable
    file_serialize = logger_settings.file.serialize

    console_formatter = create_formatter(
        serialize=console_serialize, pre_chain=processors
    )
    file_formatter = None

    if file_enabled:
        if file_serialize == console_serialize:
            file_formatter = console_formatter
        else:
            file_formatter = create_formatter(
                serialize=file_serialize, pre_chain=processors
            )

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(console_formatter)

    console_level = logger_settings.console.level or logger_settings.level
    stream_handler.setLevel(console_level)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(stream_handler)

    if file_enabled and file_formatter is not None:
        file_handler = create_file_handler(
            file_logger_settings=logger_settings.file,
            formatter=file_formatter,
            fallback_level=logger_settings.level,
        )
        root_logger.addHandler(file_handler)

    if logger_settings.otlp_enabled:
        otlp_logger_provider = get_logger_provider()
        otlp_handler = LoggingHandler(
            level=logging.INFO,
            logger_provider=otlp_logger_provider,
        )
        root_logger.addHandler(otlp_handler)

    root_logger.setLevel(logger_settings.level)

    for _log in ["uvicorn", "uvicorn.error"]:
        logging.getLogger(_log).handlers.clear()
        logging.getLogger(_log).propagate = True
