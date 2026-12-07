from collections import defaultdict
from collections.abc import Iterable

from stratum.domain.graph import DependencyGraph
from stratum.domain.models import Evidence, ModuleDependency


class GraphBuilder:
    def build(
        self, modules: Iterable[str], dependencies: Iterable[ModuleDependency]
    ) -> DependencyGraph:
        evidence_by_edge: dict[tuple[str, str], list[Evidence]] = defaultdict(list)
        for edge in dependencies:
            evidence_by_edge[edge.source_module, edge.target_module].extend(edge.evidence)

        edges = tuple(
            ModuleDependency(source, target, tuple(evidence))
            for (source, target), evidence in evidence_by_edge.items()
        )
        return DependencyGraph(tuple(modules), edges)
