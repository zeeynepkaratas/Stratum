from datetime import datetime

import pytest

from stratum.application.errors import AnalysisError
from stratum.infrastructure.git_commit_source import GitCommitSource


def test_first_parent_snapshots_include_merge_empty_rename_and_delete(git_repo):
    path, git = git_repo
    old_path = path / "original.py"
    old_path.write_bytes(b"import a\n")
    (path / "README.txt").write_text("outside Python", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "initial")
    git("switch", "-c", "side")
    (path / "side.py").write_bytes(b"import b\n")
    git("add", ".")
    git("commit", "-m", "side-only")
    git("switch", "main")
    git("mv", "original.py", "renamed.py")
    git("commit", "-m", "rename")
    git("merge", "--no-ff", "side", "-m", "merge")
    git("commit", "--allow-empty", "-m", "empty")
    git("rm", "side.py")
    git("commit", "-m", "delete")
    (path / "renamed.py").write_bytes(b"local uncommitted text\n")
    before = git("status", "--porcelain")

    source = GitCommitSource(path)
    history = source.history()
    assert history.history_complete
    assert [commit.message for commit in history.commits] == ["initial", "rename", "merge", "empty", "delete"]
    snapshots = [source.python_blobs(commit) for commit in history.commits]
    assert [[blob.file_path for blob in snapshot] for snapshot in snapshots] == [
        ["original.py"], ["renamed.py"], ["renamed.py", "side.py"], ["renamed.py", "side.py"], ["renamed.py"],
    ]
    assert snapshots[0][0].sha == snapshots[1][0].sha
    assert source.read_blob(snapshots[-1][0].sha) == b"import a\n"
    assert (path / "renamed.py").read_bytes() == b"local uncommitted text\n"
    assert git("status", "--porcelain") == before
    assert git("branch", "--show-current") == "main"


def test_history_filters_keep_contiguous_mainline_with_skewed_timestamps(git_repo):
    path, git = git_repo
    for name, date in [("root", "01"), ("in range", "04"), ("skewed", "02"), ("tip", "05")]:
        git("commit", "--allow-empty", "-m", name, date=f"2026-12-{date}T12:00:00+03:00")

    source = GitCommitSource(path)
    since = datetime.fromisoformat("2026-12-03T00:00:00+03:00")
    filtered = source.history(since=since)
    assert not filtered.history_complete
    assert [commit.message for commit in filtered.commits] == ["in range", "skewed", "tip"]
    limited = source.history(max_commits=2)
    assert not limited.history_complete
    assert limited == source.history(since=since, max_commits=2)
    assert [commit.message for commit in limited.commits] == ["skewed", "tip"]
    assert source.history(max_commits=4).history_complete
    assert source.history(since=datetime.fromisoformat("2026-12-06T00:00:00+03:00")).commits == ()
    assert [commit.message for commit in GitCommitSource(path, "HEAD~2").history().commits] == ["root", "in range"]


def test_shallow_boundary_does_not_report_complete_history(git_repo):
    path, git = git_repo
    git("commit", "--allow-empty", "-m", "root")
    git("commit", "--allow-empty", "-m", "tip")
    # Git treats the listed commit as a shallow boundary even if its parent object exists.
    (path / ".git" / "shallow").write_text(git("rev-parse", "HEAD") + "\n", encoding="ascii")

    history = GitCommitSource(path).history()

    assert [commit.message for commit in history.commits] == ["tip"]
    assert not history.history_complete


def test_invalid_repository_empty_head_invalid_revision_and_non_blob_are_distinct(git_repo):
    path, git = git_repo
    with pytest.raises(AnalysisError, match="Invalid Git repository"):
        GitCommitSource(path / "unknown")
    with pytest.raises(AnalysisError, match="no valid HEAD"):
        GitCommitSource(path).history()

    git("commit", "--allow-empty", "-m", "root")
    with pytest.raises(AnalysisError, match="Invalid Git revision"):
        GitCommitSource(path, "unknown-ref").history()
    with pytest.raises(AnalysisError, match="not a blob"):
        GitCommitSource(path).read_blob(git("rev-parse", "HEAD"))
