import json
from dataclasses import asdict

from stratum.application.commit_import_reader import CommitImportReader
from stratum.application.graph_builder import GraphBuilder
from stratum.application.module_resolver import ModuleResolver
from stratum.application.rule_engine import RuleEngine
from stratum.domain.rules.edge_predicates import SourceLayer
from stratum.domain.rules.forbidden_dependency import ForbiddenDependencyRule
from stratum.infrastructure.ast_import_extractor import AstImportExtractor
from stratum.infrastructure.disk_parse_cache import DiskParseCache
from stratum.infrastructure.git_commit_source import GitCommitSource


def test_disk_cache_distinguishes_missing_empty_versioned_and_corrupt_entries(tmp_path):
    sha = "a" * 40
    cache = DiskParseCache(tmp_path)
    assert cache.get(sha, 1) is None
    cache.put(sha, 1, ())
    assert cache.get(sha, 1) == ()
    assert cache.get(sha, 2) is None
    path = tmp_path / "v1" / f"{sha}.json"
    path.write_text('[{"kind": "import", "file_path": "wrong.py"}]', encoding="utf-8")
    assert cache.get(sha, 1) is None
    assert (cache.hits, cache.misses) == (1, 3)


def test_rename_reuses_raw_imports_and_produces_equal_findings_with_cache_on_or_off(git_repo):
    path, git = git_repo
    for name, content in {
        "pkg/a/view.py": b"from . import db\n",
        "pkg/a/db.py": b"",
        "pkg/b/db.py": b"",
    }.items():
        file = path / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content)
    git("add", ".")
    git("commit", "-m", "initial")
    git("mv", "pkg/a/view.py", "pkg/b/view.py")
    git("commit", "-m", "move view")

    source = GitCommitSource(path)
    extractor = AstImportExtractor()
    layers = {"pkg.a.view": "view", "pkg.b.view": "view"}
    rule = ForbiddenDependencyRule("K1", SourceLayer("view"), layers.get, "View imports data", "Use a service")
    engine = RuleEngine((rule,))

    def findings_for(reader):
        findings = []
        for commit in source.history().commits:
            blobs = source.python_blobs(commit)
            resolver = ModuleResolver(blob.file_path for blob in blobs)
            edges = (
                edge for blob in blobs for edge in resolver.resolve(blob.file_path, reader.read(blob)).dependencies
            )
            graph = GraphBuilder().build(resolver.modules, edges)
            findings.extend(engine.evaluate(graph))
        return findings

    cache_dir = path.parent / "cache"
    cold_cache = DiskParseCache(cache_dir)
    cold_findings = findings_for(CommitImportReader(source, extractor, cold_cache))
    warm_cache = DiskParseCache(cache_dir)
    warm_findings = findings_for(CommitImportReader(source, extractor, warm_cache))
    uncached = findings_for(CommitImportReader(source, extractor))

    assert [finding.modules for finding in cold_findings] == [("pkg.a.view", "pkg.a.db"), ("pkg.b.view", "pkg.b.db")]
    assert [finding.evidence[0].file_path for finding in cold_findings] == ["pkg/a/view.py", "pkg/b/view.py"]
    assert cold_findings == warm_findings == uncached
    serialized = {
        json.dumps([asdict(finding) for finding in run], sort_keys=True)
        for run in (cold_findings, warm_findings, uncached)
    }
    assert len(serialized) == 1
    assert (cold_cache.hits, cold_cache.misses) == (4, 2)
    assert (warm_cache.hits, warm_cache.misses) == (6, 0)
    assert all("file_path" not in entry.read_text(encoding="utf-8") for entry in cache_dir.rglob("*.json"))
