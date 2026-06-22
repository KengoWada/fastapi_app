from typing import TYPE_CHECKING

from opentelemetry import _logs
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor

if TYPE_CHECKING:
    from opentelemetry.sdk.resources import Resource

    from settings.telemetry import OTLPLoggingSettings


def setup_otlp_logging(
    resource: "Resource", logging_settings: "OTLPLoggingSettings"
) -> None:
    """Set up OpenTelemetry logging based on the provided configuration."""

    if not logging_settings.enabled:
        return

    log_exporter = OTLPLogExporter(
        endpoint=logging_settings.endpoint, insecure=logging_settings.insecure
    )
    log_provider = LoggerProvider(resource=resource)
    log_provider.add_log_record_processor(BatchLogRecordProcessor(log_exporter))

    _logs.set_logger_provider(log_provider)
