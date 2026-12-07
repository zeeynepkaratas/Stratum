import json
from dataclasses import asdict

from stratum.application.report_model import ReportModel


class JsonReporter:
    def render(self, report: ReportModel) -> str:
        payload = {
            "schema_version": 1,
            "history_complete": report.history_complete,
            "commits": [
                {
                    "sha": record.commit.sha,
                    "message": record.commit.message,
                    "committed_at": record.commit.committed_at.isoformat(),
                    "active_count": record.active_count,
                }
                for record in report.commits
            ],
            "events": [
                {"commit_sha": event.commit.sha, "status": event.status.value, **asdict(event.finding)}
                for event in report.events
            ],
            "coverage": [
                {"commit_sha": record.commit.sha, **asdict(record.coverage)} for record in report.commits
            ],
            "warnings": [
                {"commit_sha": record.commit.sha, "message": warning}
                for record in report.commits
                for warning in record.warnings
            ],
        }
        return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
