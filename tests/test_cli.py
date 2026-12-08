import json
import subprocess
import sys
from pathlib import Path


DEMO_RULES = Path(__file__).resolve().parents[1] / "demo.yaml"
VIEW_PATH = "src/stratum_demo/ui/view.py"
FORBIDDEN_IMPORT = b"from stratum_demo.data import db\n"


def _run(*args):
    return subprocess.run(
        (sys.executable, "-m", "stratum.interface.main", *map(str, args)), capture_output=True
    )


def _initial_commit(path, git):
    for relative_path in (VIEW_PATH, "src/stratum_demo/data/db.py"):
        file = path / relative_path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"")
    git("add", ".")
    git("commit", "-m", "initial", date="2026-12-01T12:00:00+00:00")
    return path / VIEW_PATH


def test_analyze_terminal_console_json_and_history_options(git_repo):
    path, git = git_repo
    view = _initial_commit(path, git)
    view.write_bytes(FORBIDDEN_IMPORT)
    git("commit", "-am", "introduce finding", date="2026-12-03T12:00:00+00:00")
    view.write_bytes(b"")
    git("commit", "-am", "resolve", date="2026-12-04T12:00:00+00:00")

    base = ("analyze", "--repo", path, "--rules", DEMO_RULES)
    console = _run(*base)
    assert console.returncode == 0, console.stderr.decode("utf-8")
    assert b"[new] K1" in console.stdout and b"[resolved] K1" in console.stdout
    assert b"stratum_demo.ui.view, stratum_demo.data.db" in console.stdout

    report_path = path.parent / "rapor.json"
    output = _run(*base, "--format", "json", "--output", report_path)
    assert output.returncode == 0 and output.stdout == b""
    report_bytes = report_path.read_bytes()
    uncached = _run(*base, "--format", "json", "--no-cache")
    assert uncached.returncode == 0 and uncached.stdout == report_bytes
    assert "Erişimi servis üzerinden yönlendir.".encode() in report_bytes

    payload = json.loads(report_bytes)
    assert set(payload) == {"schema_version", "history_complete", "commits", "events", "coverage", "warnings"}
    assert payload["schema_version"] == 1 and payload["history_complete"]
    assert [commit["active_count"] for commit in payload["commits"]] == [0, 1, 0]
    assert [event["status"] for event in payload["events"]] == ["new", "resolved"]
    assert payload["events"][1]["commit_sha"] == payload["commits"][-1]["sha"]
    assert payload["events"][1]["evidence"] == [
        {"file_path": VIEW_PATH, "line_number": 1, "statement": FORBIDDEN_IMPORT.decode().strip()}
    ]
    assert payload["coverage"][-1]["matched_modules"] == 2
    assert git("status", "--porcelain") == ""

    html_path = path.parent / "rapor.html"
    html = _run(*base, "--format", "html", "--output", html_path)
    assert html.returncode == 0 and html.stdout == b""
    embedded = html_path.read_text(encoding="utf-8").split('id="report-data">', 1)[1].split("</script>", 1)[0]
    html_payload = json.loads(embedded)
    assert html_payload["events"] == payload["events"]
    assert html_payload["graphs"][payload["commits"][1]["sha"]]["edges"] == [
        ["stratum_demo.ui.view", "stratum_demo.data.db"]
    ]
    assert html_payload["graphs"][payload["commits"][-1]["sha"]]["edges"] == []

    cropped = _run(*base, "--since", "2026-12-02", "--max-commits", "2", "--format", "json")
    assert cropped.returncode == 0
    cropped_payload = json.loads(cropped.stdout)
    assert not cropped_payload["history_complete"]
    assert [event["status"] for event in cropped_payload["events"]] == ["baseline_present", "resolved"]

    earlier = _run(*base, "--rev", "HEAD~1", "--format", "json")
    assert earlier.returncode == 0
    assert json.loads(earlier.stdout)["commits"][-1]["message"] == "introduce finding"


def test_check_returns_0_1_or_2_and_checks_committed_head(git_repo):
    path, git = git_repo
    view = _initial_commit(path, git)
    base = ("check", "--repo", path, "--rules", DEMO_RULES)

    assert _run(*base).returncode == 0
    view.write_bytes(FORBIDDEN_IMPORT)
    assert _run(*base).returncode == 0
    git("commit", "-am", "introduce finding")
    assert _run(*base).returncode == 1
    view.write_bytes(b"")
    assert _run(*base).returncode == 1
    git("commit", "-am", "resolve")
    assert _run(*base).returncode == 0

    invalid = _run("check", "--repo", path / "missing", "--rules", DEMO_RULES)
    assert invalid.returncode == 2 and b"Invalid Git repository" in invalid.stderr
    assert invalid.stdout == b"" and b"Traceback" not in invalid.stderr


def test_check_fails_instead_of_passing_when_layer_coverage_is_incomplete(git_repo):
    path, git = git_repo
    view = _initial_commit(path, git)
    view.write_bytes(FORBIDDEN_IMPORT)
    git("commit", "-am", "introduce finding")
    demo_rules = DEMO_RULES.read_text(encoding="utf-8")

    def check_with(rules_text, *options):
        rules = path.parent / "rules.yaml"
        rules.write_text(rules_text, encoding="utf-8")
        return _run("check", "--repo", path, "--rules", rules, *options)

    wrong_root = check_with(demo_rules.replace('paket_kokleri: ["src"]', 'paket_kokleri: ["lib"]'))
    assert wrong_root.returncode == 2, wrong_root.stdout
    assert "paket_kokleri" in wrong_root.stderr.decode("utf-8")
    assert check_with(
        demo_rules.replace('paket_kokleri: ["src"]', 'paket_kokleri: ["lib"]'), "--allow-unmatched"
    ).returncode == 2

    # A typo in the UI pattern leaves the view unmatched and would silently disable K1.
    typo = demo_rules.replace("stratum_demo.ui", "stratum_demo.gui")
    unmatched = check_with(typo)
    assert unmatched.returncode == 2, unmatched.stdout
    assert "stratum_demo.ui.view" in unmatched.stderr.decode("utf-8")
    assert b"Traceback" not in unmatched.stderr
    assert check_with(typo, "--allow-unmatched").returncode == 0

    (path / "src/stratum_demo/shared.py").write_bytes(b"from stratum_demo.data import db\n")
    view.write_bytes(b"from stratum_demo import shared\n")
    git("add", ".")
    git("commit", "-m", "route the import through an unlayered module")
    laundered = check_with(demo_rules)
    assert laundered.returncode == 2 and "stratum_demo.shared" in laundered.stderr.decode("utf-8")
    assert check_with(demo_rules, "--allow-unmatched").returncode == 0


def test_cli_reports_bad_yaml_output_paths_and_arguments(git_repo):
    path, git = git_repo
    _initial_commit(path, git)
    rules = path.parent / "bad.yaml"
    rules.write_text("surum: 2\n", encoding="utf-8")

    help_result = _run("--help")
    assert help_result.returncode == 0
    assert "Git geçmişinde" in help_result.stdout.decode("utf-8")

    invalid_rules = _run("analyze", "--repo", path, "--rules", rules)
    assert invalid_rules.returncode == 2
    assert b"bad.yaml" in invalid_rules.stderr and b"surum" in invalid_rules.stderr
    assert b"Traceback" not in invalid_rules.stderr

    base = ("analyze", "--repo", path, "--rules", DEMO_RULES)
    invalid_output = _run(*base, "--format", "json", "--output", path / "missing" / "report.json")
    assert invalid_output.returncode == 2
    assert b"report.json" in invalid_output.stderr and b"Traceback" not in invalid_output.stderr

    assert _run(*base, "--max-commits", "0").returncode == 2
    assert _run(*base, "--since", "not-a-date").returncode == 2
