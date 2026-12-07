from dataclasses import dataclass

from stratum.domain.graph import DependencyGraph
from stratum.domain.models import Evidence, ViolationCandidate, scc_violation_id


@dataclass(frozen=True)
class NoCyclesRule:
    rule_id: str
    reason: str
    suggestion: str

    def evaluate(self, graph: DependencyGraph) -> tuple[ViolationCandidate, ...]:
        outgoing: dict[str, list[str]] = {module: [] for module in graph.modules}
        incoming: dict[str, list[str]] = {module: [] for module in graph.modules}
        for edge in graph.dependencies:
            outgoing[edge.source_module].append(edge.target_module)
            incoming[edge.target_module].append(edge.source_module)

        groups = sorted(
            group
            for group in _strongly_connected_components(outgoing, incoming)
            if len(group) > 1 or group[0] in outgoing[group[0]]
        )
        group_by_module = {module: index for index, group in enumerate(groups) for module in group}
        evidence_by_group: list[list[Evidence]] = [[] for _ in groups]
        for edge in graph.dependencies:
            index = group_by_module.get(edge.source_module)
            if index is not None and index == group_by_module.get(edge.target_module):
                evidence_by_group[index].extend(edge.evidence)

        return tuple(
            ViolationCandidate(
                violation_id=scc_violation_id(self.rule_id, frozenset(group)),
                rule_id=self.rule_id,
                modules=group,
                reason=self.reason,
                suggestion=self.suggestion,
                evidence=tuple(evidence),
            )
            for group, evidence in zip(groups, evidence_by_group, strict=True)
        )


def _strongly_connected_components(
    outgoing: dict[str, list[str]], incoming: dict[str, list[str]]
) -> list[tuple[str, ...]]:
    """Find SCCs with Kosaraju's two iterative depth-first traversals."""
    finished = []
    visited: set[str] = set()
    for start in outgoing:
        if start in visited:
            continue
        visited.add(start)
        traversal = [(start, iter(outgoing[start]))]
        while traversal:
            module, neighbors = traversal[-1]
            neighbor = next(neighbors, None)
            if neighbor is None:
                finished.append(module)
                traversal.pop()
            elif neighbor not in visited:
                visited.add(neighbor)
                traversal.append((neighbor, iter(outgoing[neighbor])))

    groups = []
    visited.clear()
    for start in reversed(finished):
        if start in visited:
            continue
        visited.add(start)
        group = [start]
        pending = [start]
        while pending:
            for predecessor in incoming[pending.pop()]:
                if predecessor not in visited:
                    visited.add(predecessor)
                    pending.append(predecessor)
                    group.append(predecessor)
        groups.append(tuple(sorted(group)))
    return groups
