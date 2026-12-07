from stratum.application.module_resolver import ModuleResolver
from stratum.infrastructure.ast_import_extractor import AstImportExtractor


def test_resolves_local_imports_in_a_folder_snapshot(tmp_path):
    files = {
        "src/pkg/__init__.py": "CONST = 1\n",
        "src/pkg/data/__init__.py": "",
        "src/pkg/data/db.py": "",
        "src/pkg/ui/__init__.py": "from . import view\n",
        "src/pkg/ui/view.py": (
            "from ..data import db\n"
            "from pkg import data\n"
            "from pkg import CONST\n"
            "from .. import data\n"
            "import os, requests\n"
            "from ...data import db\n"
        ),
    }
    for path, content in files.items():
        source = tmp_path / path
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(content, encoding="utf-8")

    paths = [path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*.py")]
    resolver = ModuleResolver(paths, ("src",))
    extractor = AstImportExtractor()
    path = "src/pkg/ui/view.py"
    view = resolver.resolve(path, extractor.extract((tmp_path / path).read_bytes(), file_path=path))

    assert resolver.modules == ("pkg", "pkg.data", "pkg.data.db", "pkg.ui", "pkg.ui.view")
    assert [edge.target_module for edge in view.dependencies] == ["pkg.data.db", "pkg.data", "pkg", "pkg.data"]
    assert all(edge.source_module == "pkg.ui.view" for edge in view.dependencies)
    assert view.dependencies[0].evidence[0].file_path == path
    assert view.dependencies[0].evidence[0].line_number == 1
    assert view.warnings == (
        "src/pkg/ui/view.py:3: CONST did not resolve to a submodule; using pkg",
        "src/pkg/ui/view.py:6: relative import goes beyond the package root",
    )

    path = "src/pkg/ui/__init__.py"
    init = resolver.resolve(path, extractor.extract((tmp_path / path).read_bytes(), file_path=path))
    assert [(edge.source_module, edge.target_module) for edge in init.dependencies] == [("pkg.ui", "pkg.ui.view")]


def test_package_wins_over_same_name_file_in_same_root():
    resolver = ModuleResolver(("pkg.py", "pkg/__init__.py", "pkg/child.py", "app.py"))
    imports = AstImportExtractor().extract(b"from pkg import child\n", file_path="app.py")

    assert resolver.warnings == ("pkg.py: duplicate module pkg; using pkg/__init__.py",)
    assert resolver.resolve("app.py", imports).dependencies[0].target_module == "pkg.child"


def test_resolves_symbols_from_plain_modules_without_a_package_warning():
    resolver = ModuleResolver(("pkg/models.py", "pkg/view.py"))
    imports = AstImportExtractor().extract(b"from pkg.models import Entry\n", file_path="pkg/view.py")

    result = resolver.resolve("pkg/view.py", imports)

    assert [item.target_module for item in result.dependencies] == ["pkg.models"]
    assert result.warnings == ()


def test_resolves_same_raw_relative_import_against_each_snapshot_path():
    resolver = ModuleResolver(("pkg/a/view.py", "pkg/a/db.py", "pkg/b/view.py", "pkg/b/db.py"))
    imports = AstImportExtractor().extract(b"from . import db\n", file_path="pkg/a/view.py")

    assert resolver.resolve("pkg/a/view.py", imports).dependencies[0].target_module == "pkg.a.db"
    assert resolver.resolve("pkg\\b\\view.py", imports).dependencies[0].target_module == "pkg.b.db"


def test_importing_a_name_from_the_current_package_does_not_create_a_cycle():
    path = "pkg/__init__.py"
    imports = AstImportExtractor().extract(b"VERSION = 1\nfrom . import VERSION\n", file_path=path)

    result = ModuleResolver((path,)).resolve(path, imports)

    assert result.dependencies == ()
    assert result.warnings == ("pkg/__init__.py:2: VERSION may be a name in the current package",)
