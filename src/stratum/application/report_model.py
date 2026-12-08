from dataclasses import dataclass

from stratum.application.layers import LayerCoverage
from stratum.domain.graph import DependencyGraph
from stratum.domain.models import CommitInfo, ViolationEvent, ViolationStatus


@dataclass(frozen=True)
class CommitReport:
    commit: CommitInfo
    coverage: LayerCoverage
    events: tuple[ViolationEvent, ...]
    warnings: tuple[str, ...]
    graph: DependencyGraph | None = None

    @property
    def active_count(self) -> int:
        return sum(event.status != ViolationStatus.RESOLVED for event in self.events)


@dataclass(frozen=True)
class ReportModel:
    history_complete: bool
    commits: tuple[CommitReport, ...]
    # Layer names and glob patterns in rule-file order, so views can stack modules by layer.
    layers: tuple[tuple[str, tuple[str, ...]], ...] = ()

    @property
    def events(self) -> tuple[ViolationEvent, ...]:
        return tuple(event for commit in self.commits for event in commit.events)

    @property
    def active_count(self) -> int:
        return self.commits[-1].active_count if self.commits else 0
