import json
from base64 import b64encode
from hashlib import sha256
from html.parser import HTMLParser

from stratum.application.graph_builder import GraphBuilder
from stratum.application.layers import LayerCoverage
from stratum.application.report_model import CommitReport, ReportModel
from stratum.domain.models import Evidence, ModuleDependency, ViolationCandidate, ViolationEvent, ViolationStatus
from stratum.interface.reporters.html_reporter import HtmlReporter
from stratum.interface.reporters.json_reporter import JsonReporter


class _ReportParser(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.blocks = {}
        self.tags = []
        self.policy = ""
        self._block = None
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags.append((tag, attrs))
        if tag in {"script", "style"}:
            self._block = attrs.get("id", tag)
            assert self._block not in self.blocks
            self.blocks[self._block] = ""
        if attrs.get("http-equiv") == "Content-Security-Policy":
            self.policy = attrs["content"]

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self._block = None

    def handle_data(self, data):
        if self._block is not None:
            self.blocks[self._block] += data


def test_html_payload_matches_json_and_cannot_turn_evidence_into_markup(commit):
    sentinel = '</script><em data-sentinel="report">&örnek</em>'
    evidence = Evidence("pkg/ui.py", 3, sentinel)
    graph = GraphBuilder().build(("pkg.ui", "pkg.data"), (ModuleDependency("pkg.ui", "pkg.data", (evidence,)),))
    finding = ViolationCandidate(
        "K1|forbidden|pkg.ui|pkg.data", "K1", ("pkg.ui", "pkg.data"), sentinel, "Katmanı ayır.", (evidence,)
    )
    event = ViolationEvent(commit, ViolationStatus.NEW, finding)
    report = ReportModel(True, (CommitReport(commit, LayerCoverage(2, 2, ()), (event,), (sentinel,), graph),))

    parser = _ReportParser(HtmlReporter(sentinel).render(report))
    payload = json.loads(parser.blocks["report-data"])

    assert payload.pop("repository") == sentinel
    assert payload.pop("language") == "tr"
    assert payload.pop("layers") == []
    assert payload.pop("generator").startswith("Stratum")
    assert payload.pop("graphs")[commit.sha] == {
        "modules": ["pkg.data", "pkg.ui"], "edges": [["pkg.ui", "pkg.data"]], "layers": {},
    }
    assert payload == json.loads(JsonReporter().render(report))
    assert "<" not in parser.blocks["report-data"]
    assert not any("data-sentinel" in attrs for _, attrs in parser.tags)
    assert not any("src" in attrs or "href" in attrs for _, attrs in parser.tags)
    assert set(parser.blocks) == {"style", "script", "report-data"}
    for block in ("style", "script"):
        digest = b64encode(sha256(parser.blocks[block].encode()).digest()).decode()
        assert f"{block}-src 'sha256-{digest}'" in parser.policy
    assert "default-src 'none'" in parser.policy


def test_graph_layers_are_matched_in_python_even_for_unusual_patterns(commit):
    graph = GraphBuilder().build(("pkg.ui", "pkg.data", "pkg.misc"), ())
    report = ReportModel(
        True,
        (CommitReport(commit, LayerCoverage(3, 2, ("pkg.misc",)), (), (), graph),),
        (("ui", ("pkg.ui",)), ("data", ("pkg.data", "pkg.data.*")), ("odd", ("[",))),
    )

    payload = json.loads(_ReportParser(HtmlReporter("repo").render(report)).blocks["report-data"])

    # The browser only reads these results; it never compiles the YAML globs itself.
    assert payload["layers"] == ["ui", "data", "odd"]
    assert payload["graphs"][commit.sha]["layers"] == {"pkg.ui": "ui", "pkg.data": "data"}


def test_empty_html_report_has_no_graph_snapshots():
    parser = _ReportParser(HtmlReporter("empty").render(ReportModel(False, ())))
    payload = json.loads(parser.blocks["report-data"])

    assert payload["commits"] == [] and payload["graphs"] == {}


def test_workspace_report_links_back_to_analysis_and_includes_timeline():
    parser = _ReportParser(HtmlReporter("demo", workspace=True).render(ReportModel(False, ())))

    assert any(tag == "a" and attrs.get("href") == "/" for tag, attrs in parser.tags)
    assert any(attrs.get("id") == "commit-track" for _, attrs in parser.tags)
