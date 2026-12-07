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

    @property
    def events(self) -> tuple[ViolationEvent, ...]:
        return tuple(event for commit in self.commits for event in commit.events)

    @property
    def active_count(self) -> int:
        return self.commits[-1].active_count if self.commits else 0
