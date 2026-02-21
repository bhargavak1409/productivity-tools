"""Tests for service registry."""

from gateway.app.registry import Registry, ServiceEntry


def _make_services() -> list[ServiceEntry]:
    return [
        ServiceEntry(
            name="dictation",
            prefix="/api/dictation",
            target="http://localhost:8010",
            health_path="/health",
        ),
        ServiceEntry(
            name="search",
            prefix="/api/search",
            target="http://localhost:8020",
            health_path="/health",
        ),
    ]


class TestRegistry:
    def test_find_exact_prefix(self):
        registry = Registry(services=_make_services())
        result = registry.find_service("/api/dictation")
        assert result is not None
        svc, remaining = result
        assert svc.name == "dictation"
        assert remaining == "/"

    def test_find_with_remaining_path(self):
        registry = Registry(services=_make_services())
        result = registry.find_service("/api/dictation/transcribe")
        assert result is not None
        svc, remaining = result
        assert svc.name == "dictation"
        assert remaining == "/transcribe"

    def test_find_search_service(self):
        registry = Registry(services=_make_services())
        result = registry.find_service("/api/search/search")
        assert result is not None
        svc, remaining = result
        assert svc.name == "search"
        assert remaining == "/search"

    def test_find_no_match(self):
        registry = Registry(services=_make_services())
        result = registry.find_service("/api/unknown/endpoint")
        assert result is None

    def test_all_services(self):
        services = _make_services()
        registry = Registry(services=services)
        assert len(registry.all_services()) == 2

    def test_empty_registry(self):
        registry = Registry(services=[])
        assert registry.find_service("/api/dictation") is None
        assert registry.all_services() == []
