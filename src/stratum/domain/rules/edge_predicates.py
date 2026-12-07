from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

from stratum.domain.models import ModuleDependency


class EdgePredicate(Protocol):
    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        """Evaluate an edge against the mapping of module names to layers."""
        ...


@dataclass(frozen=True)
class SourceLayer:
    layer: str

    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        return context.get(edge.source_module) == self.layer


@dataclass(frozen=True)
class TargetLayer:
    layer: str

    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        return context.get(edge.target_module) == self.layer


@dataclass(frozen=True)
class ExcludedSource:
    modules: frozenset[str]

    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        return edge.source_module in self.modules


@dataclass(frozen=True)
class And:
    operands: tuple[EdgePredicate, ...]

    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        return all(predicate.matches(edge, context) for predicate in self.operands)


@dataclass(frozen=True)
class Or:
    operands: tuple[EdgePredicate, ...]

    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        return any(predicate.matches(edge, context) for predicate in self.operands)


@dataclass(frozen=True)
class Not:
    operand: EdgePredicate

    def matches(self, edge: ModuleDependency, context: Mapping[str, str]) -> bool:
        return not self.operand.matches(edge, context)
