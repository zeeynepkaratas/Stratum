import pytest

from stratum.application.errors import AnalysisError
from stratum.infrastructure.ast_import_extractor import AstImportExtractor


def test_extracts_aliases_relative_imports_and_exact_source():
    source = 'etiket = "ç"; import a, b as bee\nfrom ..data import (\n    db as store,\n    schema,\n)\n'
    imports = AstImportExtractor().extract(source.encode(), file_path="pkg/ui/view.py")

    assert [(ref.kind, ref.module, ref.name, ref.alias, ref.level) for ref in imports] == [
        ("import", None, "a", None, 0),
        ("import", None, "b", "bee", 0),
        ("from", "data", "db", "store", 2),
        ("from", "data", "schema", None, 2),
    ]
    assert [ref.line_number for ref in imports] == [1, 1, 2, 2]
    assert imports[1].statement == "import a, b as bee"
    assert imports[2].statement == "from ..data import (\n    db as store,\n    schema,\n)"


def test_finds_static_nested_imports_and_ignores_dynamic_calls():
    source = b"if TYPE_CHECKING:\n    import model\ndef work():\n    import service\n    importlib.import_module(name)\n"
    imports = AstImportExtractor().extract(source, file_path="pkg/view.py")

    assert [(ref.name, ref.line_number) for ref in imports] == [("model", 2), ("service", 4)]


def test_honors_python_encoding_cookie():
    source = "# coding: latin-1\nimport café\n".encode("latin-1")
    imports = AstImportExtractor().extract(source, file_path="src/view.py")

    assert imports[0].name == "café"
    assert imports[0].statement == "import café"


def test_syntax_errors_include_path_and_line():
    with pytest.raises(AnalysisError, match=r"src/view\.py:2:"):
        AstImportExtractor().extract(b"import model\nfrom broken import\n", file_path="src/view.py")
