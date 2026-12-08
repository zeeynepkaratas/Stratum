import json
from base64 import b64encode
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
from string import Template

from stratum.application.errors import AnalysisError
from stratum.application.layers import match_layer
from stratum.application.report_model import ReportModel
from stratum.interface.reporters.json_reporter import report_payload


class HtmlReporter:
    def __init__(self, repository_name: str, *, workspace: bool = False, language: str = "tr") -> None:
        self._repository_name = repository_name
        self._workspace = workspace
        self._language = language

    def render(self, report: ReportModel) -> str:
        payload = report_payload(report)
        payload["repository"] = self._repository_name
        payload["language"] = self._language
        patterns = dict(report.layers)
        payload["layers"] = list(patterns)
        payload["generator"] = f"Stratum {_package_version()}"
        payload["graphs"] = {
            record.commit.sha: {
                "modules": record.graph.modules,
                "edges": [(edge.source_module, edge.target_module) for edge in record.graph.dependencies],
                "layers": _layers_of(record.graph.modules, patterns),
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
        navigation = '<a class="nav-link" href="/" data-i18n="nav_new">Yeni analiz</a>' if self._workspace else (
            '<span class="nav-label" data-i18n="nav_offline">Çevrimdışı rapor</span>'
        )
        return template.substitute(style=style, script=script, payload=serialized, policy=policy, navigation=navigation)


def _layers_of(modules, patterns) -> dict[str, str]:
    """Map each module to its layer with the analysis engine's matcher; the browser never re-implements it."""
    layers = {}
    for module in modules:
        try:
            layer = match_layer(module, patterns)
        except AnalysisError:
            layer = None
        if layer is not None:
            layers[module] = layer
    return layers


def _source_hash(value: str) -> str:
    return "sha256-" + b64encode(sha256(value.encode("utf-8")).digest()).decode("ascii")


def _package_version() -> str:
    try:
        return version("stratum-arch")
    except PackageNotFoundError:
        return ""
