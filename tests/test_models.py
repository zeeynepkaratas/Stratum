from dataclasses import FrozenInstanceError, replace

import pytest

from stratum.domain.graph import DependencyGraph
from stratum.domain.models import (
    Evidence,
    ImportReference,
    ModuleDependency,
    ViolationCandidate,
    ViolationEvent,
    ViolationStatus,
    forbidden_dependency_id,
    scc_violation_id,
)


def test_graph_preserves_direction_isolated_nodes_and_evidence(dependency):
    reverse = ModuleDependency("demo.data", "demo.ui", (Evidence("demo/data.py", 1, "import demo.ui"),))
    graph = DependencyGraph(("demo.ui", "demo.data", "demo.idle"), (dependency, reverse))

    assert graph.modules == ("demo.data", "demo.idle", "demo.ui")
    assert graph.dependencies == (reverse, dependency)
    assert [item.line_number for item in dependency.evidence] == [2, 6]
    assert len(dependency.evidence) == 2


def test_graph_rejects_unknown_endpoints_and_duplicate_edges(dependency):
    with pytest.raises(ValueError, match="endpoint"):
        DependencyGraph(("demo.ui",), (dependency,))

    with pytest.raises(ValueError, match="directed pair"):
        DependencyGraph(("demo.ui", "demo.data"), (dependency, dependency))


def test_import_reference_keeps_relative_import_without_a_file_path():
    reference = ImportReference("from", None, "db", "database", 1, 3, "from . import db as database")

    assert (reference.module, reference.name, reference.alias, reference.level) == (None, "db", "database", 1)
    assert not hasattr(reference, "file_path")
    with pytest.raises(ValueError, match="absolute"):
        replace(reference, level=0)


def test_finding_identity_survives_evidence_changes_and_event_keeps_evidence(commit, dependency):
    identity = forbidden_dependency_id("K1", dependency.source_module, dependency.target_module)
    finding = ViolationCandidate(
        identity, "K1", (dependency.source_module, dependency.target_module),
        "UI imports data directly", "Use the service layer", dependency.evidence,
    )
    updated = replace(finding, evidence=(Evidence("demo/ui.py", 10, "import demo.data"),))
    event = ViolationEvent(commit, ViolationStatus.RESOLVED, updated)

    assert finding.violation_id == event.finding.violation_id == "K1|forbidden|demo.ui|demo.data"
    assert event.status.value == "resolved"
    assert event.finding.evidence[0].line_number == 10
    assert event.finding.suggestion == "Use the service layer"
    with pytest.raises(FrozenInstanceError):
        finding.reason = "Changed"


def test_cycle_identity_depends_on_membership():
    assert scc_violation_id("K2", frozenset(("demo.b", "demo.a"))) == "K2|scc|demo.a,demo.b"
    assert scc_violation_id("K2", frozenset(("demo.a",))) == "K2|scc|demo.a"
