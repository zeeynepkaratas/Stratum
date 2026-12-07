import json
import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _command(command, path, *options):
    return subprocess.run(
        (sys.executable, "-m", "stratum.interface.main", command, "--repo", str(path),
         "--rules", str(PROJECT_ROOT / "stratum.yaml"), "--no-cache", *options),
        capture_output=True, text=True, encoding="utf-8",
    )


def test_stratum_covers_its_own_modules_and_catches_a_reverse_import(git_repo):
    path, git = git_repo
    source = PROJECT_ROOT / "src" / "stratum"
    package = path / "src" / "stratum"
    package.parent.mkdir()
    shutil.copytree(source, package, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    git("add", ".")
    git("commit", "-m", "clean Stratum snapshot")

    clean = _command("check", path)
    assert clean.returncode == 0, clean.stdout + clean.stderr
    analyzed = _command("analyze", path, "--format", "json")
    assert analyzed.returncode == 0, analyzed.stderr
    payload = json.loads(analyzed.stdout)
    coverage = payload["coverage"][-1]
    assert coverage["total_modules"] == len(tuple(package.rglob("*.py")))
    assert coverage["matched_modules"] == coverage["total_modules"]
    assert coverage["unmatched_modules"] == []
    assert payload["events"] == []
    assert payload["warnings"] == []

    git("switch", "-c", "negative-control")
    (package / "domain" / "architecture_probe.py").write_text(
        "from stratum.infrastructure.disk_parse_cache import DiskParseCache\n", encoding="utf-8"
    )
    git("add", ".")
    git("commit", "-m", "add deliberate reverse dependency")
    broken = _command("check", path)
    assert broken.returncode == 1, broken.stdout + broken.stderr
    assert "SA02" in broken.stdout and "src/stratum/domain/architecture_probe.py:1" in broken.stdout

    git("switch", "main")
    assert _command("check", path).returncode == 0
