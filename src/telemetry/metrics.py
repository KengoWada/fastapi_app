from typing import TYPE_CHECKING

from opentelemetry import metrics
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader

if TYPE_CHECKING:
    from opentelemetry.sdk.resources import Resource

    from settings.telemetry import MetricsSettings


def setup_metrics(resource: "Resource", metric_settings: "MetricsSettings") -> None:
    """Set up OpenTelemetry metrics based on the provided configuration."""

    if not metric_settings.enabled:
        return

    exporter = OTLPMetricExporter(
        endpoint=metric_settings.endpoint, insecure=metric_settings.insecure
    )

    reader = PeriodicExportingMetricReader(
        exporter,
        export_interval_millis=metric_settings.export_interval,
        export_timeout_millis=metric_settings.export_timeout,
    )

    metric_provider = MeterProvider(
        resource=resource,
        metric_readers=[reader],
    )
    metrics.set_meter_provider(metric_provider)
