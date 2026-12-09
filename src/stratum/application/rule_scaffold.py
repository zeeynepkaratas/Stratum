from collections import defaultdict
from dataclasses import dataclass

from stratum.application.errors import AnalysisError
from stratum.application.module_resolver import ModuleResolver
from stratum.application.ports import CommitSource

# Conventional layer names ordered from the most stable (0) to the most concrete (3).
# A lower layer must not import a higher one, which is the usual Clean Architecture direction.
# Data-access names (data, db, storage, persistence, repositories) are deliberately left unranked:
# in a classic n-tier design they are the bottom layer that services call, in Clean Architecture an
# outer one, so any direction guessed for them would be wrong for half of the projects.
_LAYER_RANKS = {
    **dict.fromkeys(("domain", "model", "models", "entities", "entity"), 0),
    **dict.fromkeys(("application", "services", "service", "service_layer", "usecases", "use_cases"), 1),
    **dict.fromkeys(("infrastructure", "infra", "adapters", "adapter"), 2),
    **dict.fromkeys(
        ("interface", "interfaces", "ui", "api", "cli", "web", "views", "entrypoints", "presentation",
         "controllers", "handlers"),
        3,
    ),
}
# Support code stays one layer even when it has subpackages.
_SUPPORT_PACKAGES = frozenset(("tests", "test", "docs", "examples", "scripts", "benchmarks", "tools"))


@dataclass(frozen=True)
class LayerDraft:
    name: str
    patterns: tuple[str, ...]
    rank: int | None


@dataclass(frozen=True)
class RuleDraft:
    package_roots: tuple[str, ...]
    layers: tuple[LayerDraft, ...]
    forbidden: tuple[tuple[str, str], ...]


class RuleScaffolder:
    """Propose layers and rules from the module layout of the newest commit."""

    def __init__(self, source: CommitSource) -> None:
        self._source = source

    def draft(self) -> RuleDraft:
        history = self._source.history(max_commits=1)
        if not history.commits:
            raise AnalysisError("The repository has no commit to inspect")
        paths = [blob.file_path for blob in self._source.python_blobs(history.commits[-1])]
        return draft_rules(paths)


def draft_rules(paths: list[str]) -> RuleDraft:
    roots = ("src",) if any(path.replace("\\", "/").startswith("src/") for path in paths) else (".",)
    modules = ModuleResolver(paths, roots).modules
    if not modules:
        raise AnalysisError(f"No Python modules found under {', '.join(roots)}")

    children: dict[str, set[str]] = defaultdict(set)
    for module in modules:
        parts = module.split(".")
        if len(parts) > 1:
            children[parts[0]].add(parts[1])

    layers: list[LayerDraft] = []
    loose: list[str] = []
    for top in sorted({module.split(".")[0] for module in modules}):
        subpackages = sorted(
            child for child in children[top]
            if any(module.startswith(f"{top}.{child}.") for module in modules)
        )
        if top in _SUPPORT_PACKAGES or not subpackages:
            if children[top]:
                layers.append(LayerDraft(top, (top, f"{top}.*"), None))
            else:
                loose.append(top)
            continue
        for child in subpackages:
            layers.append(LayerDraft(child, (f"{top}.{child}", f"{top}.{child}.*"), _LAYER_RANKS.get(child)))
        leaves = sorted(
            f"{top}.{child}" for child in children[top] - set(subpackages)
        )
        layers.append(LayerDraft(top, (top, *leaves), None))
    if loose:
        layers.append(LayerDraft("root_modules", tuple(loose), None))

    layers = sorted(_unique_names(layers), key=lambda layer: (layer.rank is None, layer.rank or 0, layer.name))
    ranked = [layer for layer in layers if layer.rank is not None]
    forbidden = tuple(
        (lower.name, higher.name)
        for lower in ranked
        for higher in ranked
        if lower.rank < higher.rank
    )
    return RuleDraft(roots, tuple(layers), forbidden)


def _unique_names(layers: list[LayerDraft]) -> list[LayerDraft]:
    counts: dict[str, int] = defaultdict(int)
    for layer in layers:
        counts[layer.name] += 1
    return [
        LayerDraft(layer.patterns[0] if counts[layer.name] > 1 else layer.name, layer.patterns, layer.rank)
        for layer in layers
    ]
