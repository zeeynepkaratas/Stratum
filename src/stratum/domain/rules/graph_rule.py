from typing import Protocol

from stratum.domain.graph import DependencyGraph
from stratum.domain.models import ViolationCandidate


class GraphRule(Protocol):
    def evaluate(self, graph: DependencyGraph) -> tuple[ViolationCandidate, ...]: ...
