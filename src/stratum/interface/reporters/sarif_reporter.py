import json
from importlib.metadata import PackageNotFoundError, version

from stratum.application.report_model import ReportModel

_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"
_PROJECT_URL = "https://github.com/zeeynepkaratas/Stratum"


class SarifReporter:
    """SARIF 2.1.0 for GitHub code scanning: active findings of the newest commit, one result each."""

    def render(self, report: ReportModel) -> str:
        last = report.commits[-1] if report.commits else None
        active = [event for event in (last.events if last else ()) if event.status.value != "resolved"]

        rules: dict[str, dict] = {}
        results = []
        for event in active:
            finding = event.finding
            rules.setdefault(finding.rule_id, {
                "id": finding.rule_id,
                "name": finding.rule_id,
                "shortDescription": {"text": finding.reason},
                "help": {"text": finding.suggestion},
                "defaultConfiguration": {"level": "error"},
                "properties": {"tags": ["architecture"]},
            })
            locations = [_location(item.file_path, item.line_number) for item in finding.evidence]
            results.append({
                "ruleId": finding.rule_id,
                "level": "error",
                "message": {"text": f"{' → '.join(finding.modules)}: {finding.reason} {finding.suggestion}"},
                "locations": locations[:1],
                "relatedLocations": [
                    {"id": index, **location} for index, location in enumerate(locations[1:], start=1)
                ],
                "partialFingerprints": {"stratumViolation/v1": finding.violation_id},
                "properties": {"status": event.status.value, "modules": list(finding.modules)},
            })

        run = {
            "tool": {"driver": {
                "name": "Stratum",
                "informationUri": _PROJECT_URL,
                "semanticVersion": _package_version(),
                "rules": list(rules.values()),
            }},
            "results": results,
        }
        return json.dumps({"$schema": _SCHEMA, "version": "2.1.0", "runs": [run]}, ensure_ascii=False, indent=2) + "\n"


def _location(path: str, line: int) -> dict:
    return {"physicalLocation": {
        "artifactLocation": {"uri": path, "uriBaseId": "%SRCROOT%"},
        "region": {"startLine": line},
    }}


def _package_version() -> str:
    try:
        return version("stratum-arch")
    except PackageNotFoundError:
        return "0.0.0"
