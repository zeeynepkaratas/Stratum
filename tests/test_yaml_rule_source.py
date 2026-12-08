from pathlib import Path

import pytest
import yaml

from stratum.application.errors import AnalysisError
from stratum.application.graph_builder import GraphBuilder
from stratum.application.module_resolver import ModuleResolver
from stratum.application.rule_engine import RuleEngine
from stratum.infrastructure.ast_import_extractor import AstImportExtractor
from stratum.infrastructure.yaml_rule_source import YamlRuleSource


DEMO_RULES = Path(__file__).resolve().parents[1] / "demo.yaml"


def test_demo_yaml_runs_both_rules_on_a_python_snapshot():
    config = YamlRuleSource().load(DEMO_RULES)
    sources = {
        "src/stratum_demo/ui/__init__.py": b"",
        "src/stratum_demo/ui/view.py": b"from stratum_demo.data import db\n",
        "src/stratum_demo/data/db.py": b"",
        "src/stratum_demo/service/a.py": b"from . import b\n",
        "src/stratum_demo/service/b.py": b"from . import a\n",
        "src/stratum_demo/helper.py": b"",
    }
    resolver = ModuleResolver(sources, config.package_roots)
    extractor = AstImportExtractor()
    edges = [
        edge
        for path, source in sources.items()
        for edge in resolver.resolve(path, extractor.extract(source, file_path=path)).dependencies
    ]
    graph = GraphBuilder().build(resolver.modules, edges)

    findings = RuleEngine(config.rules).evaluate(graph)
    coverage = config.coverage(graph.modules)

    assert [finding.violation_id for finding in findings] == [
        "K1|forbidden|stratum_demo.ui.view|stratum_demo.data.db",
        "K2|scc|stratum_demo.service.a,stratum_demo.service.b",
    ]
    assert findings[0].reason == "UI doğrudan veri katmanını tanımamalı."
    assert findings[0].evidence[0].line_number == 1
    assert coverage.total_modules == 6
    assert coverage.matched_modules == 5
    assert coverage.unmatched_modules == ("stratum_demo.helper",)


def test_source_exception_from_yaml_excludes_only_the_named_module(tmp_path):
    data = yaml.safe_load(DEMO_RULES.read_text(encoding="utf-8"))
    data["kurallar"][0]["istisna_kaynak_moduller"] = ["stratum_demo.ui.view"]
    path = tmp_path / "rules.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    config = YamlRuleSource().load(path)
    sources = {
        "src/stratum_demo/ui/view.py": b"import stratum_demo.data.db\n",
        "src/stratum_demo/ui/other.py": b"import stratum_demo.data.db\n",
        "src/stratum_demo/data/db.py": b"",
    }
    resolver = ModuleResolver(sources, config.package_roots)
    extractor = AstImportExtractor()
    graph = GraphBuilder().build(
        resolver.modules,
        (edge for path, source in sources.items()
         for edge in resolver.resolve(path, extractor.extract(source, file_path=path)).dependencies),
    )

    assert [finding.modules for finding in RuleEngine(config.rules).evaluate(graph)] == [
        ("stratum_demo.ui.other", "stratum_demo.data.db"),
    ]


@pytest.mark.parametrize(
    ("original", "replacement", "message"),
    [
        ("surum: 1", "surum: true", "surum: expected schema version 1"),
        ('paket_kokleri: ["src"]', 'paket_kokleri: "src"', "paket_kokleri: expected a nonempty list"),
        ('paket_kokleri: ["src"]', 'paket_kokleri: ["../src"]', "expected a repository-relative path"),
        ("id: K2", "id: K1", "duplicate rule ID"),
        ("tur: dongu_yasagi", "tur: bilinmeyen", "unknown rule type"),
        ("hedef_katman: veri", "hedef_katman: bilinmeyen", "unknown layer"),
        ('    gerekce: "Karşılıklı import değişimi zorlaştırır."\n', "", "gerekce: expected a nonempty string"),
        ('"stratum_demo.data.*"', '"stratum_demo.ui.*"', "also belongs to layer"),
    ],
)
def test_configuration_errors_include_the_file_and_field(tmp_path, original, replacement, message):
    path = tmp_path / "rules.yaml"
    demo = DEMO_RULES.read_text(encoding="utf-8")
    assert original in demo
    path.write_text(demo.replace(original, replacement, 1), encoding="utf-8")

    with pytest.raises(AnalysisError, match=message) as error:
        YamlRuleSource().load(path)
    assert str(error.value).startswith(str(path))


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("# nothing\n", "YAML document is empty"),
        ("surum: 1\nkatmanlar: [\n", r"rules\.yaml:\d+:\d+:"),
        ("surum: 1\nsurum: 2\n", r"rules\.yaml:2:1: Duplicate key"),
        ("surum: !!python/name:len\n", r"rules\.yaml:1:8: could not determine a constructor"),
    ],
)
def test_empty_malformed_duplicate_and_non_safe_yaml(tmp_path, content, message):
    path = tmp_path / "rules.yaml"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(AnalysisError, match=message):
        YamlRuleSource().load(path)


def test_overlapping_globs_fail_when_a_local_module_matches_both_layers(tmp_path):
    path = tmp_path / "rules.yaml"
    demo = DEMO_RULES.read_text(encoding="utf-8")
    path.write_text(demo.replace('"stratum_demo.data.*"', '"stratum_demo.*"'), encoding="utf-8")
    config = YamlRuleSource().load(path)

    with pytest.raises(AnalysisError, match=r"stratum_demo\.ui\.view.*arayuz, veri"):
        config.coverage(("stratum_demo.ui.view",))


ENGLISH_RULES = """version: 1
package_roots: ["src"]
layers:
  arayuz: ["stratum_demo.ui", "stratum_demo.ui.*"]
  is_mantigi: ["stratum_demo.service", "stratum_demo.service.*"]
  veri: ["stratum_demo.data", "stratum_demo.data.*"]
rules:
  - id: K1
    type: forbidden_dependency
    source_layer: arayuz
    target_layer: veri
    except_source_modules: []
    reason: "UI doğrudan veri katmanını tanımamalı."
    fix: "Erişimi servis üzerinden yönlendir."
  - id: K2
    type: no_cycles
    reason: "Karşılıklı import değişimi zorlaştırır."
    fix: "Bağımlılık yönünü değiştir."
"""


def test_english_keys_build_the_same_configuration_as_turkish_keys(tmp_path):
    path = tmp_path / "rules.yaml"
    path.write_text(ENGLISH_RULES, encoding="utf-8")

    english, turkish = YamlRuleSource().load(path), YamlRuleSource().load(DEMO_RULES)

    assert english.package_roots == turkish.package_roots
    assert dict(english.layer_patterns) == dict(turkish.layer_patterns)
    assert [type(rule) for rule in english.rules] == [type(rule) for rule in turkish.rules]
    assert [(rule.rule_id, rule.reason, rule.suggestion) for rule in english.rules] == [
        (rule.rule_id, rule.reason, rule.suggestion) for rule in turkish.rules
    ]


@pytest.mark.parametrize(
    ("original", "replacement", "message"),
    [
        ("version: 1", "surum: 1", "either Turkish or English keys"),
        ("    reason: \"UI doğrudan veri katmanını tanımamalı.\"\n", "", r"rules\[1\]\.reason: expected"),
        ("type: no_cycles", "type: cycles", r"known: dongu_yasagi, forbidden_dependency, no_cycles"),
        ("    fix: \"Bağımlılık yönünü değiştir.\"\n", "    fix: x\n    gerekce: y\n", "unknown fields: gerekce"),
    ],
)
def test_english_key_errors_use_english_field_names(tmp_path, original, replacement, message):
    path = tmp_path / "rules.yaml"
    assert original in ENGLISH_RULES
    path.write_text(ENGLISH_RULES.replace(original, replacement, 1), encoding="utf-8")

    with pytest.raises(AnalysisError, match=message):
        YamlRuleSource().load(path)
