from collections.abc import Iterable

from stratum.domain.graph import DependencyGraph
from stratum.domain.models import ViolationCandidate
from stratum.domain.rules.graph_rule import GraphRule


class RuleEngine:
    def __init__(self, rules: Iterable[GraphRule]) -> None:
        self._rules = tuple(rules)

    def evaluate(self, graph: DependencyGraph) -> tuple[ViolationCandidate, ...]:
        return tuple(finding for rule in self._rules for finding in rule.evaluate(graph))
