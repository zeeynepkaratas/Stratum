from dataclasses import replace

import pytest

from stratum.application.errors import AnalysisError
from stratum.application.violation_tracker import ViolationTracker
from stratum.domain.models import Evidence, ViolationCandidate, ViolationStatus, forbidden_dependency_id


def _finding(target="data", line=1):
    return ViolationCandidate(
        forbidden_dependency_id("K1", "ui", target), "K1", ("ui", target),
        "Direct dependency", "Use a service", (Evidence("ui.py", line, f"import {target}"),),
    )


def test_lifecycle_preserves_latest_evidence_when_resolved(commit):
    tracker = ViolationTracker(history_complete=True)
    finding = _finding()
    updated = _finding(line=3)
    commits = [replace(commit, sha=f"{index:040x}") for index in range(5)]
    observations = [(finding,), (updated,), (), (), (finding,)]

    per_commit = [tracker.record(item, entries) for item, entries in zip(commits, observations, strict=True)]
    events = [event for batch in per_commit for event in batch]

    assert [event.status for event in events] == [
        ViolationStatus.NEW, ViolationStatus.ONGOING, ViolationStatus.RESOLVED, ViolationStatus.REOPENED,
    ]
    assert [event.commit for event in events] == [commits[0], commits[1], commits[2], commits[4]]
    assert events[2].finding == updated
    assert events[2].finding.evidence[0].line_number == 3
    assert per_commit[3] == ()


def test_incomplete_history_marks_only_the_first_observation_as_baseline(commit):
    tracker = ViolationTracker(history_complete=False)
    finding = _finding()
    assert tracker.record(commit, (finding,))[0].status == ViolationStatus.BASELINE_PRESENT
    assert tracker.record(commit, (finding,))[0].status == ViolationStatus.ONGOING

    initially_clean = ViolationTracker(history_complete=False)
    assert initially_clean.record(commit, ()) == ()
    assert initially_clean.record(commit, (finding,))[0].status == ViolationStatus.NEW


def test_equal_active_counts_do_not_hide_changed_identities(commit):
    tracker = ViolationTracker(history_complete=True)
    old, new = _finding("a"), _finding("b")
    tracker.record(commit, (old,))

    events = tracker.record(commit, (new,))

    assert [(event.finding, event.status) for event in events] == [
        (old, ViolationStatus.RESOLVED), (new, ViolationStatus.NEW),
    ]


def test_duplicate_id_does_not_partially_update_tracker(commit):
    tracker = ViolationTracker(history_complete=False)
    finding = _finding()
    with pytest.raises(AnalysisError, match="Duplicate violation identity"):
        tracker.record(commit, (finding, _finding(line=2)))

    assert tracker.record(commit, (finding,))[0].status == ViolationStatus.BASELINE_PRESENT
