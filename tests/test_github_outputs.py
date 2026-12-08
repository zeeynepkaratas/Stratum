import json
import subprocess
import sys
from pathlib import Path

from stratum.application.layers import LayerCoverage
from stratum.application.report_model import CommitReport, ReportModel
from stratum.domain.models import Evidence, ViolationCandidate, ViolationEvent, ViolationStatus
from stratum.interface.reporters.console_reporter import ConsoleReporter
from stratum.interface.reporters.markdown_reporter import MarkdownReporter
from stratum.interface.reporters.sarif_reporter import SarifReporter


DEMO_RULES = Path(__file__).resolve().parents[1] / "demo.yaml"


def _report(commit, *statuses):
    evidence = (Evidence("pkg/ui.py", 3, "from pkg import data"), Evidence("pkg/ui.py", 9, "import pkg.data"))
    finding = ViolationCandidate("K1|forbidden|pkg.ui|pkg.data", "K1", ("pkg.ui", "pkg.data"),
                                 "UI | data", "Use a service", evidence)
    records = tuple(
        CommitReport(commit, LayerCoverage(2, 2, ()), (ViolationEvent(commit, status, finding),), ())
        for status in statuses
    )
    return ReportModel(True, records)


def test_sarif_lists_active_findings_with_primary_and_related_locations(commit):
    sarif = json.loads(SarifReporter().render(_report(commit, ViolationStatus.NEW)))

    run = sarif["runs"][0]
    assert sarif["version"] == "2.1.0"
    assert [rule["id"] for rule in run["tool"]["driver"]["rules"]] == ["K1"]
    result = run["results"][0]
    assert result["ruleId"] == "K1" and result["level"] == "error"
    assert result["locations"][0]["physicalLocation"]["region"]["startLine"] == 3
    assert result["relatedLocations"][0]["physicalLocation"]["region"]["startLine"] == 9
    assert result["partialFingerprints"]["stratumViolation/v1"] == "K1|forbidden|pkg.ui|pkg.data"


def test_sarif_is_empty_when_the_last_event_resolves(commit):
    sarif = json.loads(SarifReporter().render(_report(commit, ViolationStatus.NEW, ViolationStatus.RESOLVED)))

    assert sarif["runs"][0]["results"] == []


def test_markdown_summary_escapes_cells_and_shows_history(commit):
    markdown = MarkdownReporter("en").render(_report(commit, ViolationStatus.NEW, ViolationStatus.ONGOING))

    assert "## Stratum architecture check" in markdown
    assert "UI \\| data" in markdown
    assert "`pkg/ui.py:3`<br>`pkg/ui.py:9`" in markdown
    assert "### Violation history" in markdown
    assert MarkdownReporter("tr").render(ReportModel(True, ())).startswith("## Stratum mimari denetimi")


def test_console_output_follows_the_language(commit):
    english = ConsoleReporter("en").render(_report(commit, ViolationStatus.NEW))
    turkish = ConsoleReporter().render(_report(commit, ViolationStatus.NEW))

    assert "History: complete" in english and "Evidence: pkg/ui.py:3" in english
    assert "Geçmiş: tam" in turkish and "Kanıt: pkg/ui.py:3" in turkish
    assert "[new] K1" in english and "[new] K1" in turkish


def test_check_writes_sarif_and_appends_summary_even_when_it_fails(git_repo):
    path, git = git_repo
    view = path / "src/stratum_demo/ui/view.py"
    view.parent.mkdir(parents=True)
    view.write_text("from stratum_demo.data import db\n", encoding="utf-8")
    (path / "src/stratum_demo/data").mkdir(parents=True)
    (path / "src/stratum_demo/data/db.py").write_text("", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "introduce finding")
    sarif, summary = path.parent / "out.sarif", path.parent / "summary.md"
    summary.write_text("existing\n", encoding="utf-8")

    result = subprocess.run(
        (sys.executable, "-m", "stratum.interface.main", "check", "--repo", str(path), "--rules", str(DEMO_RULES),
         "--sarif", str(sarif), "--summary", str(summary), "--lang", "en"),
        capture_output=True, text=True, encoding="utf-8",
    )

    assert result.returncode == 1
    assert "Active at last commit: 1" in result.stdout
    assert json.loads(sarif.read_text(encoding="utf-8"))["runs"][0]["results"][0]["ruleId"] == "K1"
    text = summary.read_text(encoding="utf-8")
    assert text.startswith("existing\n## Stratum architecture check")
    assert "src/stratum_demo/ui/view.py:1" in text


def test_check_with_incomplete_coverage_writes_no_sarif_and_flags_the_summary(git_repo, tmp_path):
    path, git = git_repo
    (path / "src/stratum_demo").mkdir(parents=True)
    (path / "src/stratum_demo/__init__.py").write_text("", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "package")
    rules = tmp_path / "wrong-root.yaml"
    rules.write_text(DEMO_RULES.read_text(encoding="utf-8").replace('["src"]', '["missing"]'), encoding="utf-8")
    sarif, summary = tmp_path / "out.sarif", tmp_path / "summary.md"

    result = subprocess.run(
        (sys.executable, "-m", "stratum.interface.main", "check", "--repo", str(path), "--rules", str(rules),
         "--sarif", str(sarif), "--summary", str(summary), "--lang", "en"),
        capture_output=True, text=True, encoding="utf-8",
    )

    assert result.returncode == 2
    assert not sarif.exists()
    assert "SARIF not written" in result.stderr
    text = summary.read_text(encoding="utf-8")
    assert "[!WARNING]" in text and "Incomplete layer coverage" in text
    assert "No active architecture violations" not in text
    assert "✅" not in text
