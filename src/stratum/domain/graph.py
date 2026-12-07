from dataclasses import dataclass

from stratum.domain.models import ModuleDependency


@dataclass(frozen=True)
class DependencyGraph:
    """A directed graph with explicit nodes, including isolated modules."""

    modules: tuple[str, ...]
    dependencies: tuple[ModuleDependency, ...]

    def __post_init__(self) -> None:
        modules = set(self.modules)
        if "" in modules or len(modules) != len(self.modules):
            raise ValueError("Graph module names must be nonempty and unique.")

        endpoints = [(edge.source_module, edge.target_module) for edge in self.dependencies]
        if any(source not in modules or target not in modules for source, target in endpoints):
            raise ValueError("Every dependency endpoint must be a graph module.")
        if len(set(endpoints)) != len(endpoints):
            raise ValueError("Combine evidence into one dependency per directed pair.")

        object.__setattr__(self, "modules", tuple(sorted(modules)))
        object.__setattr__(
            self,
            "dependencies",
            tuple(sorted(self.dependencies, key=lambda edge: (edge.source_module, edge.target_module))),
        )
