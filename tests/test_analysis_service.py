from pathlib import Path

import pytest

from stratum.application.analysis_service import AnalysisService
from stratum.application.errors import AnalysisError
from stratum.application.ports import CommitHistory, PythonBlob
from stratum.domain.models import ViolationStatus
from stratum.infrastructure.ast_import_extractor import AstImportExtractor
from stratum.infrastructure.disk_parse_cache import DiskParseCache
from stratum.infrastructure.git_commit_source import GitCommitSource
from stratum.infrastructure.yaml_rule_source import YamlRuleSource


DEMO_RULES = Path(__file__).resolve().parents[1] / "demo.yaml"
VIEW_PATH = "src/stratum_demo/ui/view.py"
IMPORT = b"from stratum_demo.data import db\n"


def test_analyze_real_history_with_cache_and_a_cropped_baseline(git_repo):
    path, git = git_repo
    view = path / VIEW_PATH
    for name, contents in {
        VIEW_PATH: IMPORT,
        "src/stratum_demo/data/db.py": b"",
        "src/stratum_demo/helper.py": b"",
        "tools/excluded.py": b"invalid python !\n",
    }.items():
        file = path / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(contents)
    git("add", ".")
    git("commit", "-m", "introduce violation")
    for message, text in [("move statement", b"\n" + IMPORT), ("resolve", b""), ("reopen", IMPORT)]:
        view.write_bytes(text)
        git("commit", "-am", message)

    source = GitCommitSource(path)
    cache = DiskParseCache(path.parent / "cache")
    service = AnalysisService(source, AstImportExtractor(), YamlRuleSource(), cache)

    full = service.analyze(DEMO_RULES)
    cropped = service.analyze(DEMO_RULES, max_commits=3)

    assert full.history_complete
    assert [record.commit.message for record in full.commits] == [
        "introduce violation", "move statement", "resolve", "reopen",
    ]
    assert [record.active_count for record in full.commits] == [1, 1, 0, 1]
    assert [event.status for event in full.events] == [
        ViolationStatus.NEW, ViolationStatus.ONGOING, ViolationStatus.RESOLVED, ViolationStatus.REOPENED,
    ]
    assert full.events[2].finding.evidence[0].line_number == 2
    assert full.events[2].finding.evidence[0].file_path == VIEW_PATH
    assert full.commits[-1].coverage.unmatched_modules == ("stratum_demo.helper",)
    assert full.active_count == 1
    assert not cropped.history_complete
    assert [event.status for event in cropped.events] == [
        ViolationStatus.BASELINE_PRESENT, ViolationStatus.RESOLVED, ViolationStatus.REOPENED,
    ]
    assert service.analyze(DEMO_RULES) == full
    assert AnalysisService(source, AstImportExtractor(), YamlRuleSource()).analyze(DEMO_RULES) == full


class _MemoryCommitSource:
    def __init__(self, commit, view_contents):
        self.commit = commit
        self.view_contents = view_contents

    def history(self, *, since=None, max_commits=None):
        return CommitHistory((self.commit,), True)

    def python_blobs(self, commit):
        return (PythonBlob(VIEW_PATH, "a" * 40), PythonBlob("src/stratum_demo/data/db.py", "b" * 40))

    def read_blob(self, sha):
        return self.view_contents if sha == "a" * 40 else b""


def test_analyze_in_memory_without_a_git_repository(commit):
    contents = IMPORT + b"from ...outside import db\n"
    service = AnalysisService(_MemoryCommitSource(commit, contents), AstImportExtractor(), YamlRuleSource())

    report = service.analyze(DEMO_RULES)

    assert report.events[0].commit == commit
    assert report.events[0].finding.modules == ("stratum_demo.ui.view", "stratum_demo.data.db")
    assert report.commits[0].warnings == (f"{VIEW_PATH}:2: relative import goes beyond the package root",)


def test_analysis_error_includes_the_commit_and_source_location(commit):
    service = AnalysisService(_MemoryCommitSource(commit, b"\nfrom broken import\n"), AstImportExtractor(), YamlRuleSource())

    with pytest.raises(AnalysisError) as error:
        service.analyze(DEMO_RULES)

    assert f"Commit {commit.sha}: {VIEW_PATH}:2:" in str(error.value)
