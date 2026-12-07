import os
import subprocess
from datetime import UTC, datetime

import pytest

from stratum.domain.models import CommitInfo, Evidence, ModuleDependency


@pytest.fixture
def commit() -> CommitInfo:
    return CommitInfo("a" * 40, "Add a UI import", datetime(2026, 10, 20, tzinfo=UTC))


@pytest.fixture
def dependency() -> ModuleDependency:
    return ModuleDependency(
        "demo.ui",
        "demo.data",
        (
            Evidence("demo/ui.py", 6, "from demo import data"),
            Evidence("demo/ui.py", 2, "import demo.data"),
        ),
    )


@pytest.fixture
def git_repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()

    def run(*args, date=None):
        env = {
            **os.environ,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Stratum Test",
            "GIT_AUTHOR_EMAIL": "stratum@example.test",
            "GIT_COMMITTER_NAME": "Stratum Test",
            "GIT_COMMITTER_EMAIL": "stratum@example.test",
        }
        if date is not None:
            env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        return subprocess.run(
            ("git", "-C", str(path), *args), capture_output=True, text=True, check=True, env=env
        ).stdout.strip()

    run("init", "--initial-branch=main")
    run("config", "core.autocrlf", "false")
    if os.name == "nt":
        run("config", "core.longpaths", "true")
    return path, run
