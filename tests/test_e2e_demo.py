import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BUILDER = PROJECT_ROOT / "examples" / "build_demo_repo.py"
RULES = PROJECT_ROOT / "demo.yaml"


def _run(*args):
    return subprocess.run(tuple(map(str, args)), capture_output=True, text=True, encoding="utf-8")


def test_eight_commit_demo_matches_golden_events(tmp_path):
    demo = tmp_path / "demo"
    copy = tmp_path / "second demo"
    reports = tmp_path / "reports"
    for args in ((demo, "--report-dir", reports), (copy,), (demo,)):
        built = _run(sys.executable, BUILDER, *args)
        assert built.returncode == 0, built.stderr

    first_head = _run("git", "-C", demo, "rev-parse", "HEAD")
    second_head = _run("git", "-C", copy, "rev-parse", "HEAD")
    assert first_head.returncode == second_head.returncode == 0
    assert first_head.stdout == second_head.stdout

    base = (sys.executable, "-m", "stratum.interface.main")
    arguments = ("--repo", demo, "--rules", RULES, "--no-cache")
    result = _run(*base, "analyze", *arguments, "--format", "json")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert json.loads((reports / "demo.json").read_text(encoding="utf-8")) == report
    assert (reports / "demo-console.txt").read_text(encoding="utf-8").count("[resolved]") == 2
    assert 'id="report-data"' in (reports / "demo.html").read_text(encoding="utf-8")
    expected = json.loads((PROJECT_ROOT / "examples" / "expected_events.json").read_text(encoding="utf-8"))

    by_commit = defaultdict(list)
    for event in report["events"]:
        by_commit[event["commit_sha"]].append([event["violation_id"], event["status"]])
    actual = [
        {"commit": index, "active_count": entry["active_count"], "events": by_commit[entry["sha"]]}
        for index, entry in enumerate(report["commits"], start=1)
    ]
    assert actual == expected
    assert report["history_complete"]
    assert all(entry["matched_modules"] == entry["total_modules"] for entry in report["coverage"])
    assert _run(*base, "check", *arguments).returncode == 0

    cropped = _run(*base, "analyze", *arguments, "--rev", "HEAD~2", "--max-commits", "2", "--format", "json")
    assert cropped.returncode == 0, cropped.stderr
    partial = json.loads(cropped.stdout)
    assert not partial["history_complete"]
    assert [event["status"] for event in partial["events"]] == ["baseline_present", "ongoing", "new"]


def test_demo_builder_preserves_an_occupied_destination(tmp_path):
    target = tmp_path / "occupied"
    target.mkdir()
    note = target / "notes.txt"
    note.write_text("keep", encoding="utf-8")

    result = _run(sys.executable, BUILDER, target)

    assert result.returncode == 2
    assert note.read_text(encoding="utf-8") == "keep"
    assert not (target / ".git").exists()
