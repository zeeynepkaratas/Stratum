from stratum.application.report_model import ReportModel
from stratum.interface.reporters.messages import TEXT


class ConsoleReporter:
    def __init__(self, language: str = "tr") -> None:
        self._text = TEXT[language]

    def render(self, report: ReportModel) -> str:
        text = self._text
        history = text["history_complete"] if report.history_complete else text["history_partial"]
        lines = [text["header"].format(history=history, commits=len(report.commits), active=report.active_count)]
        for record in report.commits:
            commit = record.commit
            coverage = record.coverage
            lines.append(
                f"\n{commit.sha[:12]} {commit.message.splitlines()[0] if commit.message else ''}"
                + text["commit_line"].format(
                    active=record.active_count, matched=coverage.matched_modules, total=coverage.total_modules
                )
            )
            if coverage.unmatched_modules:
                lines.append(f"  {text['unmatched']}: {', '.join(coverage.unmatched_modules)}")
            for event in record.events:
                finding = event.finding
                lines.extend((
                    f"  [{event.status.value}] {finding.rule_id} | {', '.join(finding.modules)}",
                    f"    {text['reason']}: {finding.reason}",
                    f"    {text['fix']}: {finding.suggestion}",
                ))
                for evidence in finding.evidence:
                    lines.append(f"    {text['evidence']}: {evidence.file_path}:{evidence.line_number}")
            lines.extend(f"  {text['warning']}: {warning}" for warning in record.warnings)
        return "\n".join(lines) + "\n"
