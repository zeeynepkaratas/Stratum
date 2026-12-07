from stratum.application.graph_builder import GraphBuilder
from stratum.application.rule_engine import RuleEngine
from stratum.domain.models import Evidence, ModuleDependency, ViolationCandidate
from stratum.domain.rules.edge_predicates import And, ExcludedSource, Not, Or, SourceLayer, TargetLayer
from stratum.domain.rules.forbidden_dependency import ForbiddenDependencyRule
from stratum.domain.rules.no_cycles import NoCyclesRule


def _edge(source, target, line=1):
    return ModuleDependency(source, target, (Evidence(f"{source}.py", line, f"import {target}"),))


def test_graph_builder_keeps_isolated_nodes_and_all_evidence_per_direction():
    graph = GraphBuilder().build(
        ("b", "isolated", "a"), (_edge("a", "b", 2), _edge("b", "a"), _edge("a", "b", 1))
    )

    assert graph.modules == ("a", "b", "isolated")
    assert [(edge.source_module, edge.target_module) for edge in graph.dependencies] == [("a", "b"), ("b", "a")]
    assert [item.line_number for item in graph.dependencies[0].evidence] == [1, 2]


def test_forbidden_rule_can_combine_layers_and_source_exceptions():
    layers = {"view": "ui", "bridge": "ui", "db": "data", "api": "external"}
    predicate = And((
        SourceLayer("ui"),
        Or((TargetLayer("data"), TargetLayer("external"))),
        Not(ExcludedSource(frozenset({"bridge"}))),
    ))
    rule = ForbiddenDependencyRule(
        "K1",
        predicate,
        layers.get,
        "UI cannot depend directly on data sources",
        "Use the service layer",
    )
    graph = GraphBuilder().build(
        (*layers, "unmatched"),
        (_edge("view", "db"), _edge("bridge", "db"), _edge("db", "view"),
         _edge("view", "api"), _edge("unmatched", "db")),
    )

    findings = rule.evaluate(graph)
    assert [item.violation_id for item in findings] == ["K1|forbidden|view|api", "K1|forbidden|view|db"]
    finding = findings[1]
    assert finding.reason == rule.reason
    assert finding.suggestion == rule.suggestion
    changed = GraphBuilder().build(tuple(layers), (_edge("view", "db", 40),))
    updated = rule.evaluate(changed)[0]
    assert updated.violation_id == finding.violation_id
    assert updated.evidence[0].line_number == 40


def test_cycle_rule_reports_one_finding_per_group_and_uses_internal_evidence():
    edges = (
        _edge("b", "a"), _edge("a", "b"), _edge("b", "c"), _edge("c", "b"),
        _edge("c", "d", 40), _edge("d", "e"), _edge("e", "d"),
        _edge("self", "self"), _edge("outside", "a"),
    )
    modules = ("self", "e", "c", "d", "b", "a", "outside", "isolated")
    rule = NoCyclesRule("K2", "Cyclic modules are coupled", "Break the cycle")

    findings = rule.evaluate(GraphBuilder().build(modules, edges))

    assert findings == rule.evaluate(GraphBuilder().build(reversed(modules), reversed(edges)))
    assert [finding.violation_id for finding in findings] == ["K2|scc|a,b,c", "K2|scc|d,e", "K2|scc|self"]
    assert len(findings[0].evidence) == 4
    assert all(item.line_number != 40 for item in findings[0].evidence)


def test_long_acyclic_chain_does_not_depend_on_python_recursion_limit():
    modules = tuple(f"m{i:04}" for i in range(1500))
    graph = GraphBuilder().build(modules, (_edge(a, b) for a, b in zip(modules, modules[1:])))

    assert NoCyclesRule("K2", "Cycle", "Break the dependency").evaluate(graph) == ()


def test_engine_accepts_a_new_rule_via_the_graph_rule_contract():
    edge = _edge("a", "a")
    graph = GraphBuilder().build(("a",), (edge,))
    expected = ViolationCandidate("custom|a", "custom", ("a",), "Reason", "Suggestion", edge.evidence)

    class CustomRule:
        def evaluate(self, received_graph):
            assert received_graph is graph
            return (expected,)

    cycle_rule = NoCyclesRule("K2", "Cyclic modules", "Break the dependency")
    findings = RuleEngine((CustomRule(), cycle_rule)).evaluate(graph)

    assert findings == (expected, *cycle_rule.evaluate(graph))
