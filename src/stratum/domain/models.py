from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Literal


@dataclass(frozen=True)
class CommitInfo:
    sha: str
    message: str
    committed_at: datetime


@dataclass(frozen=True)
class ImportReference:
    """One imported name and its evidence within a blob, independent of its path.

    For `import x.y`, name is `x.y` and module is None. For
    `from .x import y`, name is `y`, module is `x` and level is 1.
    """

    kind: Literal["import", "from"]
    module: str | None
    name: str
    alias: str | None
    level: int
    line_number: int
    statement: str

    def __post_init__(self) -> None:
        if self.line_number < 1 or self.level < 0 or not self.name:
            raise ValueError("An import needs a name, a positive line and a valid level.")
        if self.kind == "import" and (self.module is not None or self.level != 0):
            raise ValueError("A plain import cannot specify a from module or relative level.")
        if self.kind == "from" and self.module is None and self.level == 0:
            raise ValueError("An absolute from import needs a module.")


@dataclass(frozen=True, order=True)
class Evidence:
    file_path: str
    line_number: int
    statement: str

    def __post_init__(self) -> None:
        if not self.file_path or self.line_number < 1:
            raise ValueError("Evidence needs a file path and a positive line number.")


@dataclass(frozen=True)
class ModuleDependency:
    source_module: str
    target_module: str
    evidence: tuple[Evidence, ...]

    def __post_init__(self) -> None:
        if not self.source_module or not self.target_module or not self.evidence:
            raise ValueError("A dependency needs two endpoints and source evidence.")
        object.__setattr__(self, "evidence", tuple(sorted(self.evidence)))


@dataclass(frozen=True)
class ViolationCandidate:
    """A rule finding for one commit. Historical context belongs to the tracker."""

    violation_id: str
    rule_id: str
    modules: tuple[str, ...]
    reason: str
    suggestion: str
    evidence: tuple[Evidence, ...]

    def __post_init__(self) -> None:
        required = (self.violation_id, self.rule_id, self.reason, self.suggestion)
        if not all(value.strip() for value in required):
            raise ValueError("A finding needs an identity, a rule, a reason and a suggestion.")
        if not self.modules or any(not module for module in self.modules):
            raise ValueError("A finding needs the affected modules.")
        if not self.evidence:
            raise ValueError("A finding needs source evidence.")
        object.__setattr__(self, "modules", tuple(self.modules))
        object.__setattr__(self, "evidence", tuple(sorted(self.evidence)))


def forbidden_dependency_id(rule_id: str, source: str, target: str) -> str:
    return f"{rule_id}|forbidden|{source}|{target}"


def scc_violation_id(rule_id: str, modules: frozenset[str]) -> str:
    return f"{rule_id}|scc|{','.join(sorted(modules))}"


class ViolationStatus(StrEnum):
    NEW = "new"
    ONGOING = "ongoing"
    RESOLVED = "resolved"
    REOPENED = "reopened"
    BASELINE_PRESENT = "baseline_present"


@dataclass(frozen=True)
class ViolationEvent:
    commit: CommitInfo
    status: ViolationStatus
    finding: ViolationCandidate
