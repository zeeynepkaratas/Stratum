import json
from base64 import b64encode
from hashlib import sha256
from importlib.resources import files
from string import Template

from stratum.application.report_model import ReportModel
from stratum.interface.reporters.json_reporter import report_payload


class HtmlReporter:
    def __init__(self, repository_name: str, *, workspace: bool = False) -> None:
        self._repository_name = repository_name
        self._workspace = workspace

    def render(self, report: ReportModel) -> str:
        payload = report_payload(report)
        payload["repository"] = self._repository_name
        payload["graphs"] = {
            record.commit.sha: {
                "modules": record.graph.modules,
                "edges": [(edge.source_module, edge.target_module) for edge in record.graph.dependencies],
            }
            for record in report.commits
            if record.graph is not None
        }
        serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        # Markup-like strings stay data even within the raw text of a script element.
        serialized = serialized.translate(str.maketrans({"<": "\\u003c", ">": "\\u003e", "&": "\\u0026"}))

        assets = files("stratum.interface.reporters")
        style = assets.joinpath("html_report.css").read_text(encoding="utf-8")
        script = assets.joinpath("html_report.js").read_text(encoding="utf-8")
        template = Template(assets.joinpath("html_report.html").read_text(encoding="utf-8"))
        policy = (
            f"default-src 'none'; style-src '{_source_hash(style)}'; script-src '{_source_hash(script)}'; "
            "base-uri 'none'; form-action 'none'"
        )
        navigation = '<a class="topbar-label" href="/">Yeni analiz</a>' if self._workspace else (
            '<span class="topbar-label">Çevrimdışı rapor</span>'
        )
        return template.substitute(style=style, script=script, payload=serialized, policy=policy, navigation=navigation)


def _source_hash(value: str) -> str:
    return "sha256-" + b64encode(sha256(value.encode("utf-8")).digest()).decode("ascii")
