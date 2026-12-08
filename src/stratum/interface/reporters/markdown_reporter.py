from stratum.application.report_model import CommitReport, ReportModel
from stratum.interface.reporters.messages import TEXT

# Keyed by the status value: Interface depends on the Application report model, not on Domain types.
_ICONS = {"new": "🔴", "reopened": "🟠", "ongoing": "🟡", "baseline_present": "⚪", "resolved": "🟢"}


class MarkdownReporter:
    """GitHub-flavored Markdown for job summaries and pull request comments."""

    def __init__(self, language: str = "tr", *, coverage_error: str | None = None) -> None:
        self._text = TEXT[language]
        # Set when the layer mapping is incomplete: the findings below are then not a verdict.
        self._coverage_error = coverage_error

    def render(self, report: ReportModel) -> str:
        text = self._text
        lines = [f"## {text['md_title']}", ""]
        if not report.commits:
            return "\n".join((*lines, text["md_clean"], ""))

        last = report.commits[-1]
        verdict = "⚠️" if self._coverage_error else "✅" if last.active_count == 0 else "❌"
        lines += [
            f"| {text['md_commit']} | {text['md_active']} | {text['md_coverage']} |",
            "|---|---:|---:|",
            f"| `{last.commit.sha[:12]}` {_cell(_subject(last))} | {verdict} {last.active_count} "
            f"| {last.coverage.matched_modules}/{last.coverage.total_modules} |",
            "",
        ]
        if self._coverage_error:
            lines += [
                "> [!WARNING]",
                f"> **{_cell(self._coverage_error)}**",
                ">",
                f"> {text['md_not_checked']}",
                "",
            ]
        active = [event for event in last.events if event.status.value != "resolved"]
        if not active:
            if not self._coverage_error:
                lines += [text["md_clean"], ""]
        else:
            lines += [
                f"### {text['md_findings']}",
                "",
                f"| {text['md_rule']} | {text['md_status']} | {text['md_modules']} | {text['evidence']} |",
                "|---|---|---|---|",
            ]
            for event in active:
                finding = event.finding
                modules = " → ".join(f"`{module}`" for module in finding.modules)
                evidence = "<br>".join(f"`{item.file_path}:{item.line_number}`" for item in finding.evidence)
                lines.append(
                    f"| **{_cell(finding.rule_id)}** | {_ICONS[event.status.value]} {event.status.value} "
                    f"| {modules} | {evidence} |"
                )
            lines.append("")
            for event in active:
                finding = event.finding
                lines += [
                    f"<details><summary><b>{_cell(finding.rule_id)}</b> · {_cell(', '.join(finding.modules))}</summary>",
                    "",
                    f"**{text['reason']}:** {_cell(finding.reason)}  ",
                    f"**{text['fix']}:** {_cell(finding.suggestion)}",
                    "",
                    *(f"- `{item.file_path}:{item.line_number}` — `{_code(item.statement)}`" for item in finding.evidence),
                    "",
                    "</details>",
                    "",
                ]
        if len(report.commits) > 1:
            lines += _history(report, text)
        return "\n".join(lines).rstrip("\n") + "\n"


def _history(report: ReportModel, text: dict[str, str]) -> list[str]:
    rows = [
        f"### {text['md_timeline']}",
        "",
        f"| # | {text['md_commit']} | {text['md_active']} | {text['md_events']} |",
        "|---:|---|---:|---|",
    ]
    for index, record in enumerate(report.commits, start=1):
        events = ", ".join(
            f"{_ICONS[event.status.value]} {_cell(event.finding.rule_id)} {event.status.value}"
            for event in record.events
            if event.status.value != "ongoing"
        )
        rows.append(f"| {index} | `{record.commit.sha[:7]}` {_cell(_subject(record))} | {record.active_count} | {events} |")
    return [*rows, ""]


def _subject(record: CommitReport) -> str:
    return record.commit.message.splitlines()[0] if record.commit.message else ""


def _cell(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("<", "&lt;").replace("\n", " ")


def _code(value: str) -> str:
    return " ".join(value.split()).replace("`", "'").replace("|", "\\|")
