import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from functools import partial
from pathlib import Path, PurePosixPath
from types import MappingProxyType

import yaml

from stratum.application.errors import AnalysisError
from stratum.application.layers import match_layer
from stratum.application.ports import RuleConfiguration
from stratum.application.rule_scaffold import RuleDraft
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


# The schema accepts one vocabulary per document so error messages can use the reader's own key names.
_VOCABULARIES: dict[str, dict[str, str]] = {
    "tr": {
        "version": "surum", "package_roots": "paket_kokleri", "layers": "katmanlar", "rules": "kurallar",
        "id": "id", "type": "tur", "reason": "gerekce", "fix": "duzeltme",
        "source_layer": "kaynak_katman", "target_layer": "hedef_katman",
        "exceptions": "istisna_kaynak_moduller",
    },
    "en": {
        "version": "version", "package_roots": "package_roots", "layers": "layers", "rules": "rules",
        "id": "id", "type": "type", "reason": "reason", "fix": "fix",
        "source_layer": "source_layer", "target_layer": "target_layer",
        "exceptions": "except_source_modules",
    },
}
_ROOT_KEYS = ("version", "package_roots", "layers", "rules")


@dataclass(frozen=True)
class _RuleSpec:
    rule_id: str
    reason: str
    suggestion: str
    values: Mapping[str, object]
    field: str
    words: Mapping[str, str]


def _vocabulary(root: Mapping[str, object]) -> Mapping[str, str]:
    used = [
        language for language, words in _VOCABULARIES.items()
        if any(words[key] in root for key in _ROOT_KEYS)
    ]
    if len(used) > 1:
        raise AnalysisError("YAML document: use either Turkish or English keys, not both")
    return _VOCABULARIES[used[0] if used else "tr"]


def _parse_document(document: object) -> RuleConfiguration:
    if document is None:
        raise AnalysisError("YAML document is empty")
    root = _mapping(document, "YAML document")
    words = _vocabulary(root)
    _only_keys(root, {words[key] for key in _ROOT_KEYS}, "YAML document")
    version = root.get(words["version"])
    if type(version) is not int or version != 1:
        raise AnalysisError(f"{words['version']}: expected schema version 1")

    roots_field = words["package_roots"]
    package_roots = _text_list(root.get(roots_field), roots_field)
    for root_path in package_roots:
        normalized = PurePosixPath(root_path.replace("\\", "/"))
        if normalized.is_absolute() or ".." in normalized.parts or ":" in normalized.as_posix():
            raise AnalysisError(f"{roots_field}: expected a repository-relative path, got {root_path!r}")

    layers = MappingProxyType(_parse_layers(root.get(words["layers"]), words["layers"]))
    entries = root.get(words["rules"])
    if not isinstance(entries, list) or not entries:
        raise AnalysisError(f"{words['rules']}: expected a nonempty list")

    rules = []
    seen_ids = set()
    for index, entry in enumerate(entries, start=1):
        field = f"{words['rules']}[{index}]"
        values = _mapping(entry, field)
        rule_id = _text(values.get(words["id"]), f"{field}.{words['id']}")
        if "|" in rule_id:
            raise AnalysisError(f"{field}.{words['id']}: '|' is reserved for violation identities")
        if rule_id in seen_ids:
            raise AnalysisError(f"{field}.{words['id']}: duplicate rule ID {rule_id!r}")
        seen_ids.add(rule_id)
        rule_type = _text(values.get(words["type"]), f"{field}.{words['type']}")
        factory = _RULE_FACTORIES.get(rule_type)
        if factory is None:
            known = ", ".join(sorted(_RULE_FACTORIES))
            raise AnalysisError(f"{field}.{words['type']}: unknown rule type {rule_type!r} (known: {known})")
        reason = _text(values.get(words["reason"]), f"{field}.{words['reason']}")
        suggestion = _text(values.get(words["fix"]), f"{field}.{words['fix']}")
        rules.append(factory(_RuleSpec(rule_id, reason, suggestion, values, field, words), layers))

    return RuleConfiguration(package_roots, layers, tuple(rules))


def _parse_layers(value: object, field: str) -> dict[str, tuple[str, ...]]:
    mapping = _mapping(value, field)
    if not mapping:
        raise AnalysisError(f"{field}: expected at least one layer")

    layers = {}
    pattern_owners: dict[str, str] = {}
    for key, patterns in mapping.items():
        layer = _text(key, field)
        if layer in layers:
            raise AnalysisError(f"{field}: duplicate layer {layer!r}")
        globs = _text_list(patterns, f"{field}.{layer}")
        for glob in globs:
            owner = pattern_owners.setdefault(glob, layer)
            if owner != layer:
                raise AnalysisError(f"{field}.{layer}: pattern {glob!r} also belongs to layer {owner!r}")
        layers[layer] = globs
    return layers


def _common_keys(words: Mapping[str, str]) -> set[str]:
    return {words[key] for key in ("id", "type", "reason", "fix")}


def _forbidden(spec: _RuleSpec, layers: Mapping[str, tuple[str, ...]]) -> GraphRule:
    words = spec.words
    allowed = _common_keys(words) | {words["source_layer"], words["target_layer"], words["exceptions"]}
    _only_keys(spec.values, allowed, spec.field)
    source = _read_layer(spec, words["source_layer"], layers)
    target = _read_layer(spec, words["target_layer"], layers)
    exceptions = _text_list(
        spec.values.get(words["exceptions"], []), f"{spec.field}.{words['exceptions']}", allow_empty=True
    )
    predicate = And((SourceLayer(source), TargetLayer(target), Not(ExcludedSource(frozenset(exceptions)))))
    return ForbiddenDependencyRule(spec.rule_id, predicate, partial(match_layer, patterns=layers), spec.reason, spec.suggestion)


def _no_cycles(spec: _RuleSpec, _layers: Mapping[str, tuple[str, ...]]) -> GraphRule:
    _only_keys(spec.values, _common_keys(spec.words), spec.field)
    return NoCyclesRule(spec.rule_id, spec.reason, spec.suggestion)


# Each rule type has a Turkish and an English name; both build the same rule.
_RULE_FACTORIES: dict[str, Callable[[_RuleSpec, Mapping[str, tuple[str, ...]]], GraphRule]] = {
    "yasak_bagimlilik": _forbidden,
    "forbidden_dependency": _forbidden,
    "dongu_yasagi": _no_cycles,
    "no_cycles": _no_cycles,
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


_STARTER_TEXT = {
    "tr": {
        "header": (
            "# Stratum mimari kuralları. `stratum init` bu dosyayı deponun modül yapısından üretti.\n"
            "# Katman desenlerini ve kuralları projenize göre düzenleyin, sonra `stratum check` çalıştırın.\n"
        ),
        "unranked": "# Bu katmanlar için kural önerilmedi. Gerekirse yasak bağımlılık kuralı ekleyin: {names}\n",
        "reason": "{source} katmanı {target} katmanına bağımlı olmamalı.",
        "fix": "İhtiyacı {source} katmanında tanımlanan bir arayüz (port) üzerinden karşılayın.",
        "cycle_reason": "Döngüsel importlar modülleri birlikte değişmeye zorlar.",
        "cycle_fix": "Ortak sorumluluğu ayrı bir modüle taşıyın veya bağımlılığı bir arayüzle tersine çevirin.",
        "forbidden": "yasak_bagimlilik",
        "cycles": "dongu_yasagi",
    },
    "en": {
        "header": (
            "# Stratum architecture rules, generated by `stratum init` from the repository layout.\n"
            "# Adjust the layer patterns and rules to your project, then run `stratum check`.\n"
        ),
        "unranked": "# No rules were proposed for these layers. Add forbidden dependencies if needed: {names}\n",
        "reason": "The {source} layer must not depend on the {target} layer.",
        "fix": "Depend on an interface (port) owned by the {source} layer instead.",
        "cycle_reason": "Import cycles force modules to change together.",
        "cycle_fix": "Move the shared responsibility into its own module or invert the dependency with an interface.",
        "forbidden": "forbidden_dependency",
        "cycles": "no_cycles",
    },
}


def render_starter_rules(draft: RuleDraft, language: str = "tr") -> str:
    """Write a rule draft as a commented YAML document in the requested key vocabulary."""
    words, text = _VOCABULARIES[language], _STARTER_TEXT[language]

    def quoted(value: str) -> str:
        return json.dumps(value, ensure_ascii=False)

    def listed(values: Iterable[str]) -> str:
        return "[" + ", ".join(quoted(value) for value in values) + "]"

    lines = [
        text["header"],
        f"{words['version']}: 1",
        f"{words['package_roots']}: {listed(draft.package_roots)}",
        f"{words['layers']}:",
        *(f"  {quoted(layer.name)}: {listed(layer.patterns)}" for layer in draft.layers),
    ]
    unranked = [layer.name for layer in draft.layers if layer.rank is None]
    if unranked:
        lines.append(text["unranked"].format(names=", ".join(unranked)).rstrip("\n"))
    lines.append(f"{words['rules']}:")
    for source, target in draft.forbidden:
        lines += [
            f"  - {words['id']}: {quoted(f'no-{source}-to-{target}')}",
            f"    {words['type']}: {text['forbidden']}",
            f"    {words['source_layer']}: {quoted(source)}",
            f"    {words['target_layer']}: {quoted(target)}",
            f"    {words['reason']}: {quoted(text['reason'].format(source=source, target=target))}",
            f"    {words['fix']}: {quoted(text['fix'].format(source=source))}",
        ]
    lines += [
        f"  - {words['id']}: \"no-cycles\"",
        f"    {words['type']}: {text['cycles']}",
        f"    {words['reason']}: {quoted(text['cycle_reason'])}",
        f"    {words['fix']}: {quoted(text['cycle_fix'])}",
    ]
    return "\n".join(lines) + "\n"
