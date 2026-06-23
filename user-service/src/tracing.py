"""OpenTelemetry tracing setup — fails silently if collector is unavailable."""
import logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

logger = logging.getLogger(__name__)


def configure_tracing(service_name: str, otlp_endpoint: str) -> None:
    # Skip tracing if no endpoint configured
    if not otlp_endpoint:
        logger.info("Tracing disabled — no OTLP_ENDPOINT set")
        return

    try:
        resource = Resource.create({"service.name": service_name})
        provider = TracerProvider(resource=resource)
        exporter = OTLPSpanExporter(
            endpoint=otlp_endpoint,
            insecure=True,
        )
        provider.add_span_processor(
            BatchSpanProcessor(
                exporter,
                # Reduce retry noise when collector is down
                max_export_batch_size=512,
                schedule_delay_millis=5000,
            )
        )
        trace.set_tracer_provider(provider)
        FastAPIInstrumentor().instrument()
        HTTPXClientInstrumentor().instrument()
        logger.info(f"Tracing configured — exporting to {otlp_endpoint}")
    except Exception as e:
        logger.warning(f"Tracing setup failed, running without traces: {e}")
