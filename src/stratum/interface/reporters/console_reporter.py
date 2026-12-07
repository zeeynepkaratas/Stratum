from stratum.application.report_model import ReportModel


class ConsoleReporter:
    def render(self, report: ReportModel) -> str:
        history = "tam" if report.history_complete else "eksik"
        lines = [f"Stratum | Geçmiş: {history} | Commit: {len(report.commits)} | Son aktif ihlal: {report.active_count}"]
        for record in report.commits:
            commit = record.commit
            coverage = record.coverage
            lines.append(
                f"\n{commit.sha[:12]} {commit.message.splitlines()[0] if commit.message else ''}"
                f" | Aktif: {record.active_count}"
                f" | Katman kapsamı: {coverage.matched_modules}/{coverage.total_modules}"
            )
            if coverage.unmatched_modules:
                lines.append(f"  Katmansız: {', '.join(coverage.unmatched_modules)}")
            for event in record.events:
                finding = event.finding
                lines.extend((
                    f"  [{event.status.value}] {finding.rule_id} | {', '.join(finding.modules)}",
                    f"    Gerekçe: {finding.reason}",
                    f"    Düzeltme: {finding.suggestion}",
                ))
                for evidence in finding.evidence:
                    lines.append(f"    Kanıt: {evidence.file_path}:{evidence.line_number}")
            lines.extend(f"  Uyarı: {warning}" for warning in record.warnings)
        return "\n".join(lines) + "\n"
