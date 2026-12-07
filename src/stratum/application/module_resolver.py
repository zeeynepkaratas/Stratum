from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import PurePosixPath

from stratum.application.errors import AnalysisError
from stratum.domain.models import Evidence, ImportReference, ModuleDependency


@dataclass(frozen=True)
class ResolvedImports:
    dependencies: tuple[ModuleDependency, ...]
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class _Module:
    name: str
    path: PurePosixPath
    is_package: bool
    root_priority: int


class ModuleResolver:
    """Index local modules using repository-relative paths from one snapshot."""

    def __init__(self, python_paths: Iterable[str], package_roots: Iterable[str] = (".",)) -> None:
        roots = tuple(dict.fromkeys(_repository_path(root) for root in package_roots))
        candidates = []
        for path in sorted({_repository_path(path) for path in python_paths}):
            candidate = _module_for_path(path, roots)
            if candidate is not None:
                candidates.append(candidate)

        self._by_name: dict[str, _Module] = {}
        warnings = []
        for module in sorted(candidates, key=lambda item: (item.root_priority, not item.is_package, item.path)):
            selected = self._by_name.setdefault(module.name, module)
            if selected != module:
                warnings.append(f"{module.path}: duplicate module {module.name}; using {selected.path}")

        self._by_path = {module.path: module for module in self._by_name.values()}
        self.modules = tuple(sorted(self._by_name))
        self.warnings = tuple(warnings)

    def is_indexed(self, file_path: str) -> bool:
        return _repository_path(file_path) in self._by_path

    def resolve(self, file_path: str, imports: Iterable[ImportReference]) -> ResolvedImports:
        path = _repository_path(file_path)
        module = self._by_path.get(path)
        if module is None:
            return ResolvedImports((), ())

        dependencies = []
        warnings = []
        for reference in imports:
            target, warning = self._resolve_import(module, reference)
            if warning is not None:
                warnings.append(f"{path}:{reference.line_number}: {warning}")
            if target is not None:
                evidence = Evidence(path.as_posix(), reference.line_number, reference.statement)
                dependencies.append(ModuleDependency(module.name, target, (evidence,)))
        return ResolvedImports(tuple(dependencies), tuple(warnings))

    def _resolve_import(self, source: _Module, reference: ImportReference) -> tuple[str | None, str | None]:
        if reference.kind == "import":
            return (reference.name if reference.name in self._by_name else None), None

        base = reference.module or ""
        if reference.level:
            package = source.name.split(".")
            if not source.is_package:
                package.pop()
            if reference.level > len(package):
                return None, "relative import goes beyond the package root"
            package_base = ".".join(package[: len(package) - reference.level + 1])
            base = f"{package_base}.{base}" if base else package_base

        base_module = self._by_name.get(base)
        if reference.name != "*" and (base_module is None or base_module.is_package):
            submodule = f"{base}.{reference.name}"
            if submodule in self._by_name:
                return submodule, None
        if base_module is None:
            return None, None
        if base == source.name and reference.level and reference.module is None:
            return None, f"{reference.name} may be a name in the current package"
        if reference.name == "*" or not base_module.is_package:
            return base, None
        return base, f"{reference.name} did not resolve to a submodule; using {base}"


def _repository_path(path: str) -> PurePosixPath:
    normalized = PurePosixPath(path.replace("\\", "/"))
    if normalized.is_absolute() or ".." in normalized.parts or ":" in normalized.as_posix():
        raise AnalysisError(f"Expected a repository-relative path: {path}")
    return normalized


def _module_for_path(path: PurePosixPath, roots: tuple[PurePosixPath, ...]) -> _Module | None:
    if path.suffix != ".py":
        return None
    matches = [(index, root) for index, root in enumerate(roots) if path.is_relative_to(root)]
    if not matches:
        return None
    priority, root = max(matches, key=lambda match: len(match[1].parts))
    relative = path.relative_to(root)
    is_package = relative.name == "__init__.py"
    parts = relative.parent.parts if is_package else relative.with_suffix("").parts
    if not parts or any(not part.isidentifier() for part in parts):
        return None
    return _Module(".".join(parts), path, is_package, priority)
