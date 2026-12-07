from collections.abc import Iterable

from stratum.application.errors import AnalysisError
from stratum.domain.models import CommitInfo, ViolationCandidate, ViolationEvent, ViolationStatus


class ViolationTracker:
    def __init__(self, *, history_complete: bool) -> None:
        self._first_is_baseline = not history_complete
        self._active: dict[str, ViolationCandidate] = {}
        self._seen: set[str] = set()

    def record(self, commit: CommitInfo, findings: Iterable[ViolationCandidate]) -> tuple[ViolationEvent, ...]:
        current: dict[str, ViolationCandidate] = {}
        for finding in findings:
            identity = finding.violation_id
            if identity in current:
                raise AnalysisError(f"Duplicate violation identity {identity!r}")
            current[identity] = finding

        events = []
        for identity in sorted(self._active.keys() | current.keys()):
            if identity not in current:
                events.append(ViolationEvent(commit, ViolationStatus.RESOLVED, self._active[identity]))
                continue

            if self._first_is_baseline:
                status = ViolationStatus.BASELINE_PRESENT
            elif identity in self._active:
                status = ViolationStatus.ONGOING
            elif identity in self._seen:
                status = ViolationStatus.REOPENED
            else:
                status = ViolationStatus.NEW
            events.append(ViolationEvent(commit, status, current[identity]))

        self._active = current
        self._seen.update(current)
        self._first_is_baseline = False
        return tuple(events)
