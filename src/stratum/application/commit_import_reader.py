from stratum.application.ports import CommitSource, ImportExtractor, ParseCache, PythonBlob
from stratum.domain.models import ImportReference


class CommitImportReader:
    def __init__(
        self, source: CommitSource, extractor: ImportExtractor, cache: ParseCache | None = None
    ) -> None:
        self._source = source
        self._extractor = extractor
        self._cache = cache

    def read(self, blob: PythonBlob) -> tuple[ImportReference, ...]:
        cache = self._cache
        version = self._extractor.schema_version
        if cache is not None:
            cached = cache.get(blob.sha, version)
            if cached is not None:
                return cached

        imports = self._extractor.extract(self._source.read_blob(blob.sha), file_path=blob.file_path)
        if cache is not None:
            cache.put(blob.sha, version, imports)
        return imports
