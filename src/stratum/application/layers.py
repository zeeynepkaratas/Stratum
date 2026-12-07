from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fnmatch import fnmatchcase

from stratum.application.errors import AnalysisError


@dataclass(frozen=True)
class LayerCoverage:
    total_modules: int
    matched_modules: int
    unmatched_modules: tuple[str, ...]


def match_layer(module: str, patterns: Mapping[str, tuple[str, ...]]) -> str | None:
    matches = [layer for layer, globs in patterns.items() if any(fnmatchcase(module, glob) for glob in globs)]
    if len(matches) > 1:
        raise AnalysisError(f"Module {module!r} matches multiple layers: {', '.join(sorted(matches))}")
    return matches[0] if matches else None


def measure_coverage(modules: Iterable[str], patterns: Mapping[str, tuple[str, ...]]) -> LayerCoverage:
    unique_modules = sorted(set(modules))
    unmatched = tuple(module for module in unique_modules if match_layer(module, patterns) is None)
    return LayerCoverage(len(unique_modules), len(unique_modules) - len(unmatched), unmatched)
