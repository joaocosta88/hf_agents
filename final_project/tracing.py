"""Sends traces to a local Phoenix, if PHOENIX_COLLECTOR_ENDPOINT is set. Off otherwise, e.g. on the Space."""
import os

PROJECT = "gaia-agent"


def setup_tracing():
    """Returns True if tracing was turned on."""
    endpoint = os.getenv("PHOENIX_COLLECTOR_ENDPOINT")
    if not endpoint:
        return False
    try:
        from openinference.instrumentation.langchain import LangChainInstrumentor
        from phoenix.otel import register
    except ImportError:
        print("Tracing is off: run pip install -r requirements-observability.txt")
        return False
    # batch: spans go out in the background, so the agent never waits for Phoenix
    # not global: the Anthropic SDK would find it and record every call a second time, doubling the cost
    provider = register(endpoint=f"{endpoint.rstrip('/')}/v1/traces", protocol="http/protobuf",
                        project_name=PROJECT, batch=True, verbose=False, set_global_tracer_provider=False)
    LangChainInstrumentor().instrument(tracer_provider=provider)
    print(f"Tracing to {endpoint} (project {PROJECT})")
    return True
