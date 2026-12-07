from datetime import datetime
from pathlib import Path
from re import fullmatch
from stat import S_ISREG

from git import Repo
from git.exc import GitError, InvalidGitRepositoryError, NoSuchPathError
from gitdb.exc import BadName, BadObject

from stratum.application.errors import AnalysisError
from stratum.application.ports import CommitHistory, PythonBlob
from stratum.domain.models import CommitInfo


class GitCommitSource:
    def __init__(self, path: Path, revision: str = "HEAD") -> None:
        try:
            self._repo = Repo(path)
        except (InvalidGitRepositoryError, NoSuchPathError) as error:
            raise AnalysisError(f"Invalid Git repository: {path}") from error
        self._path = path
        self._revision = revision

    @property
    def git_directory(self) -> Path:
        return Path(self._repo.git_dir)

    def close(self) -> None:
        self._repo.close()

    def history(
        self, *, since: datetime | None = None, max_commits: int | None = None
    ) -> CommitHistory:
        if max_commits is not None and max_commits < 1:
            raise AnalysisError("max_commits must be positive")
        if since is not None and since.utcoffset() is None:
            raise AnalysisError("since must include a timezone")

        if self._revision == "HEAD" and not self._repo.head.is_valid():
            raise AnalysisError(f"Git repository has no valid HEAD: {self._path}")
        try:
            start = self._repo.commit(self._revision)
        except (GitError, BadName, BadObject, ValueError) as error:
            raise AnalysisError(f"Invalid Git revision {self._revision!r}: {self._path}") from error

        try:
            options = {} if since is not None or max_commits is None else {"max_count": max_commits}
            commits = list(self._repo.iter_commits(start.hexsha, first_parent=True, **options))
            if since is not None:
                # Keep intermediate commits even when their clocks are out of order.
                oldest_match = max(
                    (index for index, commit in enumerate(commits) if commit.committed_datetime >= since),
                    default=-1,
                )
                commits = commits[: oldest_match + 1]
            if max_commits is not None:
                commits = commits[:max_commits]
            complete = bool(commits) and not commits[-1].parents
            return CommitHistory(
                tuple(
                    CommitInfo(commit.hexsha, commit.message.rstrip("\n"), commit.committed_datetime)
                    for commit in reversed(commits)
                ),
                complete,
            )
        except (GitError, BadObject, OSError) as error:
            raise AnalysisError(f"Cannot read Git history in {self._path}: {error}") from error

    def python_blobs(self, commit: CommitInfo) -> tuple[PythonBlob, ...]:
        try:
            tree = self._repo.commit(commit.sha).tree
            blobs = (
                PythonBlob(item.path, item.hexsha)
                for item in tree.traverse()
                if item.type == "blob" and S_ISREG(item.mode) and item.path.endswith(".py")
            )
            return tuple(sorted(blobs, key=lambda blob: blob.file_path))
        except (GitError, BadName, BadObject, ValueError, OSError) as error:
            raise AnalysisError(f"Cannot read Git tree {commit.sha}: {error}") from error

    def read_blob(self, sha: str) -> bytes:
        if fullmatch(r"[0-9a-fA-F]{40}", sha) is None:
            raise AnalysisError(f"Invalid Git blob SHA: {sha!r}")
        try:
            stream = self._repo.odb.stream(bytes.fromhex(sha))
            if stream.type != b"blob":
                raise AnalysisError(f"Git object {sha} is not a blob")
            return stream.read()
        except (GitError, BadObject, OSError) as error:
            raise AnalysisError(f"Cannot read Git blob {sha}: {error}") from error
