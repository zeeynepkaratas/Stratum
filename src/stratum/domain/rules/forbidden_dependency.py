from collections.abc import Callable
from dataclasses import dataclass

from stratum.domain.graph import DependencyGraph
from stratum.domain.models import ViolationCandidate, forbidden_dependency_id
from stratum.domain.rules.edge_predicates import EdgePredicate


@dataclass(frozen=True)
class ForbiddenDependencyRule:
    rule_id: str
    predicate: EdgePredicate
    layer_for: Callable[[str], str | None]
    reason: str
    suggestion: str

    def evaluate(self, graph: DependencyGraph) -> tuple[ViolationCandidate, ...]:
        layers = {module: layer for module in graph.modules if (layer := self.layer_for(module)) is not None}
        return tuple(
            ViolationCandidate(
                violation_id=forbidden_dependency_id(self.rule_id, edge.source_module, edge.target_module),
                rule_id=self.rule_id,
                modules=(edge.source_module, edge.target_module),
                reason=self.reason,
                suggestion=self.suggestion,
                evidence=edge.evidence,
            )
            for edge in graph.dependencies
            if self.predicate.matches(edge, layers)
        )
