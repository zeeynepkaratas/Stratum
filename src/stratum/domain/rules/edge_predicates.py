from collections.abc import Mapping
from typing import Protocol

from stratum.domain.models import ModuleDependency


class EdgePredicate(Protocol):
    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        """Evaluate an edge against the mapping of module names to layers."""
        ...
