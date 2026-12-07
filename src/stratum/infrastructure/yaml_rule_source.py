from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import partial
from pathlib import Path, PurePosixPath
from types import MappingProxyType

import yaml

from stratum.application.errors import AnalysisError
from stratum.application.layers import match_layer
from stratum.application.ports import RuleConfiguration
from stratum.domain.rules.edge_predicates import And, ExcludedSource, Not, SourceLayer, TargetLayer
from stratum.domain.rules.forbidden_dependency import ForbiddenDependencyRule
from stratum.domain.rules.graph_rule import GraphRule
from stratum.domain.rules.no_cycles import NoCyclesRule


class _RulesLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        keys = set()
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode) or key.tag != "tag:yaml.org,2002:str":
                raise yaml.constructor.ConstructorError(problem="Expected a string key", problem_mark=key.start_mark)
            if key.value in keys:
                raise yaml.constructor.ConstructorError(
                    problem=f"Duplicate key {key.value!r}", problem_mark=key.start_mark
                )
            keys.add(key.value)
        return super().construct_mapping(node, deep=deep)


class YamlRuleSource:
    def load(self, path: Path) -> RuleConfiguration:
        try:
            document = yaml.load(path.read_text(encoding="utf-8-sig"), Loader=_RulesLoader)
        except (OSError, UnicodeError, yaml.YAMLError) as error:
            mark = getattr(error, "problem_mark", None)
            if mark is not None:
                raise AnalysisError(f"{path}:{mark.line + 1}:{mark.column + 1}: {error.problem}") from error
            raise AnalysisError(f"{path}: {error}") from error

        try:
            return _parse_document(document)
        except AnalysisError as error:
            raise AnalysisError(f"{path}: {error}") from error


@dataclass(frozen=True)
class _RuleSpec:
    rule_id: str
    reason: str
    suggestion: str
    values: Mapping[str, object]
    field: str


def _parse_document(document: object) -> RuleConfiguration:
    if document is None:
        raise AnalysisError("YAML document is empty")
    root = _mapping(document, "YAML document")
    _only_keys(root, {"surum", "paket_kokleri", "katmanlar", "kurallar"}, "YAML document")
    version = root.get("surum")
    if type(version) is not int or version != 1:
        raise AnalysisError("surum: expected schema version 1")

    package_roots = _text_list(root.get("paket_kokleri"), "paket_kokleri")
    for root_path in package_roots:
        normalized = PurePosixPath(root_path.replace("\\", "/"))
        if normalized.is_absolute() or ".." in normalized.parts or ":" in normalized.as_posix():
            raise AnalysisError(f"paket_kokleri: expected a repository-relative path, got {root_path!r}")

    layers = MappingProxyType(_parse_layers(root.get("katmanlar")))
    entries = root.get("kurallar")
    if not isinstance(entries, list) or not entries:
        raise AnalysisError("kurallar: expected a nonempty list")

    rules = []
    seen_ids = set()
    for index, entry in enumerate(entries, start=1):
        field = f"kurallar[{index}]"
        values = _mapping(entry, field)
        rule_id = _text(values.get("id"), f"{field}.id")
        if "|" in rule_id:
            raise AnalysisError(f"{field}.id: '|' is reserved for violation identities")
        if rule_id in seen_ids:
            raise AnalysisError(f"{field}.id: duplicate rule ID {rule_id!r}")
        seen_ids.add(rule_id)
        rule_type = _text(values.get("tur"), f"{field}.tur")
        factory = _RULE_FACTORIES.get(rule_type)
        if factory is None:
            raise AnalysisError(f"{field}.tur: unknown rule type {rule_type!r}")
        reason = _text(values.get("gerekce"), f"{field}.gerekce")
        suggestion = _text(values.get("duzeltme"), f"{field}.duzeltme")
        rules.append(factory(_RuleSpec(rule_id, reason, suggestion, values, field), layers))

    return RuleConfiguration(package_roots, layers, tuple(rules))


def _parse_layers(value: object) -> dict[str, tuple[str, ...]]:
    mapping = _mapping(value, "katmanlar")
    if not mapping:
        raise AnalysisError("katmanlar: expected at least one layer")

    layers = {}
    pattern_owners: dict[str, str] = {}
    for key, patterns in mapping.items():
        layer = _text(key, "katmanlar")
        if layer in layers:
            raise AnalysisError(f"katmanlar: duplicate layer {layer!r}")
        globs = _text_list(patterns, f"katmanlar.{layer}")
        for glob in globs:
            owner = pattern_owners.setdefault(glob, layer)
            if owner != layer:
                raise AnalysisError(f"katmanlar.{layer}: pattern {glob!r} also belongs to layer {owner!r}")
        layers[layer] = globs
    return layers


_COMMON_RULE_KEYS = {"id", "tur", "gerekce", "duzeltme"}


def _forbidden(spec: _RuleSpec, layers: Mapping[str, tuple[str, ...]]) -> GraphRule:
    _only_keys(spec.values, _COMMON_RULE_KEYS | {"kaynak_katman", "hedef_katman", "istisna_kaynak_moduller"}, spec.field)
    source = _read_layer(spec, "kaynak_katman", layers)
    target = _read_layer(spec, "hedef_katman", layers)
    exceptions = _text_list(
        spec.values.get("istisna_kaynak_moduller", []), f"{spec.field}.istisna_kaynak_moduller", allow_empty=True
    )
    predicate = And((SourceLayer(source), TargetLayer(target), Not(ExcludedSource(frozenset(exceptions)))))
    return ForbiddenDependencyRule(spec.rule_id, predicate, partial(match_layer, patterns=layers), spec.reason, spec.suggestion)


def _no_cycles(spec: _RuleSpec, _layers: Mapping[str, tuple[str, ...]]) -> GraphRule:
    _only_keys(spec.values, _COMMON_RULE_KEYS, spec.field)
    return NoCyclesRule(spec.rule_id, spec.reason, spec.suggestion)


_RULE_FACTORIES: dict[str, Callable[[_RuleSpec, Mapping[str, tuple[str, ...]]], GraphRule]] = {
    "yasak_bagimlilik": _forbidden,
    "dongu_yasagi": _no_cycles,
}


def _read_layer(spec: _RuleSpec, key: str, layers: Mapping[str, tuple[str, ...]]) -> str:
    field = f"{spec.field}.{key}"
    layer = _text(spec.values.get(key), field)
    if layer not in layers:
        raise AnalysisError(f"{field}: unknown layer {layer!r}")
    return layer


def _mapping(value: object, field: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        raise AnalysisError(f"{field}: expected a mapping")
    return value


def _only_keys(values: Mapping[str, object], allowed: set[str], field: str) -> None:
    unknown = values.keys() - allowed
    if unknown:
        raise AnalysisError(f"{field}: unknown fields: {', '.join(sorted(unknown))}")


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AnalysisError(f"{field}: expected a nonempty string")
    return value.strip()


def _text_list(value: object, field: str, *, allow_empty: bool = False) -> tuple[str, ...]:
    if not isinstance(value, list) or (not value and not allow_empty):
        expected = "a list" if allow_empty else "a nonempty list"
        raise AnalysisError(f"{field}: expected {expected}")
    return tuple(_text(item, f"{field}[{index}]") for index, item in enumerate(value, start=1))
