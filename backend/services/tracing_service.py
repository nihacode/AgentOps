# Configures OpenTelemetry tracing and exports traces to Jaeger.

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter
)


# Identify AgentOps as the service generating traces.
resource = Resource.create({
    "service.name": "agentops"
})


# Configure the global tracing provider.
provider = TracerProvider(resource=resource)

# Connect the exporter to Jaeger's OTLP gRPC receiver.
otlp_exporter = OTLPSpanExporter(
    endpoint="localhost:4317",
    insecure=True
)

# Batch completed spans before sending them to Jaeger.
processor = BatchSpanProcessor(otlp_exporter)
provider.add_span_processor(processor)

# Register the tracing provider globally.
trace.set_tracer_provider(provider)

# Create a tracer shared by AgentOps services.
tracer = trace.get_tracer("agentops.tracing")
