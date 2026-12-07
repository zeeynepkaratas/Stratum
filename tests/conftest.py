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
