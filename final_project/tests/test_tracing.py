import sys

import pytest

import tracing


def test_off_without_endpoint(monkeypatch):
    monkeypatch.delenv("PHOENIX_COLLECTOR_ENDPOINT", raising=False)
    assert tracing.setup_tracing() is False


def test_off_when_packages_are_missing(monkeypatch, capsys):
    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "http://localhost:6006")
    monkeypatch.setitem(sys.modules, "phoenix.otel", None)
    assert tracing.setup_tracing() is False
    assert "requirements-observability.txt" in capsys.readouterr().out


def test_tracer_is_not_global(monkeypatch):
    otel = pytest.importorskip("phoenix.otel")
    instrumentation = pytest.importorskip("openinference.instrumentation.langchain")
    seen = {}
    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "http://localhost:6006/")
    monkeypatch.setattr(otel, "register", lambda **kw: seen.update(kw) or "provider")
    monkeypatch.setattr(instrumentation.LangChainInstrumentor, "instrument",
                        lambda self, tracer_provider: seen.update(provider=tracer_provider))

    assert tracing.setup_tracing() is True
    assert seen["endpoint"] == "http://localhost:6006/v1/traces"
    assert seen["provider"] == "provider"
    # a global one makes the Anthropic SDK record every model call twice
    assert seen["set_global_tracer_provider"] is False
