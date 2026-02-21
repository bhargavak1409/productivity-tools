"""Service registry — loads services.json and provides service lookup."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from shared.config import _find_config_dir


@dataclass
class ServiceEntry:
    name: str
    prefix: str
    target: str
    health_path: str


def load_service_registry() -> list[ServiceEntry]:
    """Load the service registry from config/services.json."""
    config_dir = _find_config_dir()
    services_path = config_dir / "services.json"

    if not services_path.exists():
        return []

    with open(services_path) as f:
        data = json.load(f)

    return [
        ServiceEntry(
            name=svc["name"],
            prefix=svc["prefix"],
            target=svc["target"],
            health_path=svc.get("health_path", "/health"),
        )
        for svc in data.get("services", [])
    ]


class Registry:
    """In-memory service registry with lookup by prefix."""

    def __init__(self, services: list[ServiceEntry] | None = None):
        self.services = services if services is not None else load_service_registry()
        self._by_prefix = {svc.prefix: svc for svc in self.services}

    def find_service(self, path: str) -> tuple[ServiceEntry, str] | None:
        """Find a service matching the request path. Returns (service, remaining_path)."""
        for prefix, svc in self._by_prefix.items():
            if path == prefix or path.startswith(prefix + "/"):
                remaining = path[len(prefix):]
                return svc, remaining or "/"
        return None

    def all_services(self) -> list[ServiceEntry]:
        return list(self.services)
