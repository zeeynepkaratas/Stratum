from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol, TypeVar

from stratum.application.layers import LayerCoverage, measure_coverage
from stratum.domain.models import CommitInfo, ImportReference
from stratum.domain.rules.graph_rule import GraphRule


@dataclass(frozen=True)
class CommitHistory:
    commits: tuple[CommitInfo, ...]
    history_complete: bool


@dataclass(frozen=True)
class PythonBlob:
    file_path: str
    sha: str


class CommitSource(Protocol):
    def history(
        self, *, since: datetime | None = None, max_commits: int | None = None
    ) -> CommitHistory:
        """Select first-parent commits from oldest to newest and report completeness."""
        ...

    def python_blobs(self, commit: CommitInfo) -> Iterable[PythonBlob]: ...

    def read_blob(self, sha: str) -> bytes: ...


class ImportExtractor(Protocol):
    @property
    def schema_version(self) -> int: ...

    def extract(self, source: bytes, *, file_path: str) -> tuple[ImportReference, ...]:
        """Extract path-independent imports. Use the path for diagnostics only."""
        ...


@dataclass(frozen=True)
class RuleConfiguration:
    package_roots: tuple[str, ...]
    layer_patterns: Mapping[str, tuple[str, ...]]
    rules: tuple[GraphRule, ...]

    def coverage(self, modules: Iterable[str]) -> LayerCoverage:
        return measure_coverage(modules, self.layer_patterns)


class RuleSource(Protocol):
    def load(self, path: Path) -> RuleConfiguration: ...


class ParseCache(Protocol):
    def get(self, blob_sha: str, parser_schema_version: int) -> tuple[ImportReference, ...] | None:
        """Return None for a miss. An empty tuple is a cached result."""
        ...

    def put(
        self, blob_sha: str, parser_schema_version: int, imports: tuple[ImportReference, ...]
    ) -> None: ...


ReportT = TypeVar("ReportT", contravariant=True)


class Reporter(Protocol[ReportT]):
    def render(self, report: ReportT) -> str: ...
