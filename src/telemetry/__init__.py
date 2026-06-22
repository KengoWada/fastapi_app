from typing import TYPE_CHECKING

from opentelemetry._logs import get_logger_provider
from opentelemetry.metrics import get_meter_provider
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.trace import get_tracer_provider

from .logs import setup_otlp_logging
from .metrics import setup_metrics
from .traces import setup_traces

if TYPE_CHECKING:
    from settings import AppSettings
    from settings.telemetry import TelemetrySettings


def setup_telemetry(
    app_settings: "AppSettings", telemetry_settings: "TelemetrySettings"
) -> None:
    """Set up telemetry for the application, including logging, metrics, and traces."""

    if not telemetry_settings.enabled:
        return

    resource = Resource.create(
        {
            "service.name": app_settings.name,
            "service.region": app_settings.region,
            "service.environment": app_settings.environment,
        }
    )

    setup_otlp_logging(resource, telemetry_settings.otlp_logging)
    setup_metrics(resource, telemetry_settings.metrics)
    setup_traces(resource, telemetry_settings.tracing)


def shutdown_telemetry() -> None:
    """Shut down telemetry providers gracefully."""

    trace_provider = get_tracer_provider()
    if isinstance(trace_provider, TracerProvider):
        trace_provider.shutdown()

    metrics_provider = get_meter_provider()
    if isinstance(metrics_provider, MeterProvider):
        metrics_provider.shutdown()

    log_provider = get_logger_provider()
    if isinstance(log_provider, LoggerProvider):
        log_provider.shutdown()


__all__ = ["setup_telemetry", "shutdown_telemetry"]
