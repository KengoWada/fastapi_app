from typing import TYPE_CHECKING

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

if TYPE_CHECKING:
    from opentelemetry.sdk.resources import Resource

    from settings.telemetry import TracesSettings


def setup_traces(resource: "Resource", trace_settings: "TracesSettings") -> None:
    """Set up OpenTelemetry tracing based on the provided configuration."""

    if not trace_settings.enabled:
        return

    trace_exporter = OTLPSpanExporter(
        endpoint=trace_settings.endpoint, insecure=trace_settings.insecure
    )
    processor = BatchSpanProcessor(
        trace_exporter,
        max_queue_size=trace_settings.max_queue_size,
        schedule_delay_millis=trace_settings.schedule_delay,
        max_export_batch_size=trace_settings.max_export_batch_size,
    )

    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(processor)
    trace.set_tracer_provider(tracer_provider)
