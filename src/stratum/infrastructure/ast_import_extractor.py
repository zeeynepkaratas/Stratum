import ast
from io import BytesIO
from tokenize import detect_encoding
from typing import Literal

from stratum.application.errors import AnalysisError
from stratum.domain.models import ImportReference


class AstImportExtractor:
    schema_version = 1

    def extract(self, source: bytes, *, file_path: str) -> tuple[ImportReference, ...]:
        try:
            encoding, _ = detect_encoding(BytesIO(source).readline)
            text = source.decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
            tree = ast.parse(text, filename=file_path)
        except (SyntaxError, UnicodeError) as error:
            line = getattr(error, "lineno", None) or 1
            message = getattr(error, "msg", str(error))
            raise AnalysisError(f"{file_path}:{line}: {message}") from error

        visitor = _ImportVisitor(text)
        visitor.visit(tree)
        return tuple(visitor.imports)


class _ImportVisitor(ast.NodeVisitor):
    def __init__(self, source: str) -> None:
        self.source_lines = source.split("\n")
        self.imports: list[ImportReference] = []

    def visit_Import(self, node: ast.Import) -> None:
        self._record(node, "import", None, 0)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self._record(node, "from", node.module, node.level)

    def _record(
        self,
        node: ast.Import | ast.ImportFrom,
        kind: Literal["import", "from"],
        module: str | None,
        level: int,
    ) -> None:
        start = node.lineno - 1
        end = node.end_lineno - 1
        lines = [line.encode("utf-8") for line in self.source_lines[start : end + 1]]
        lines[-1] = lines[-1][: node.end_col_offset]
        lines[0] = lines[0][node.col_offset :]
        statement = b"\n".join(lines).decode("utf-8")
        self.imports.extend(
            ImportReference(kind, module, alias.name, alias.asname, level, node.lineno, statement)
            for alias in node.names
        )
