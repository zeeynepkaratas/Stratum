import json
from dataclasses import asdict
from os import replace
from pathlib import Path
from re import fullmatch
from tempfile import NamedTemporaryFile

from stratum.application.errors import AnalysisError
from stratum.domain.models import ImportReference


class DiskParseCache:
    def __init__(self, directory: Path) -> None:
        self._directory = directory
        self.hits = 0
        self.misses = 0

    def get(self, blob_sha: str, parser_schema_version: int) -> tuple[ImportReference, ...] | None:
        path = self._entry(blob_sha, parser_schema_version)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("Expected a list of import references")
            imports = tuple(_parse_reference(item) for item in data)
        except (FileNotFoundError, ValueError, TypeError):
            self.misses += 1
            return None
        except OSError as error:
            raise AnalysisError(f"Cannot read parse cache {path}: {error}") from error

        self.hits += 1
        return imports

    def put(
        self, blob_sha: str, parser_schema_version: int, imports: tuple[ImportReference, ...]
    ) -> None:
        path = self._entry(blob_sha, parser_schema_version)
        temporary = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as output:
                temporary = Path(output.name)
                json.dump([asdict(reference) for reference in imports], output, ensure_ascii=False)
            replace(temporary, path)
        except OSError as error:
            raise AnalysisError(f"Cannot write parse cache {path}: {error}") from error
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def _entry(self, blob_sha: str, parser_schema_version: int) -> Path:
        if fullmatch(r"[0-9a-fA-F]{40}", blob_sha) is None:
            raise AnalysisError(f"Invalid parse cache blob SHA: {blob_sha!r}")
        if type(parser_schema_version) is not int or parser_schema_version < 1:
            raise AnalysisError("Parse cache schema version must be a positive integer")
        return self._directory / f"v{parser_schema_version}" / f"{blob_sha.lower()}.json"


def _parse_reference(data: object) -> ImportReference:
    if not isinstance(data, dict):
        raise ValueError("Expected an import reference")
    if data.get("kind") not in ("import", "from"):
        raise ValueError("Invalid import kind")
    if any(not isinstance(data.get(key), str) for key in ("name", "statement")):
        raise ValueError("Invalid import name or statement")
    if any(data.get(key) is not None and not isinstance(data[key], str) for key in ("module", "alias")):
        raise ValueError("Invalid module or alias")
    if any(type(data.get(key)) is not int for key in ("level", "line_number")):
        raise ValueError("Invalid import level or line number")
    return ImportReference(**data)
