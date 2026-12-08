from collections.abc import Callable
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.resources import files
from pathlib import Path
from secrets import compare_digest, token_urlsafe
from string import Template
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs

from stratum.application.errors import AnalysisError
from stratum.application.report_model import ReportModel
from stratum.interface.reporters.html_reporter import HtmlReporter


_STARTER = {
    "tr": """surum: 1
paket_kokleri: ["src"]
katmanlar:
  uygulama: ["projem", "projem.*"]
kurallar:
  - id: K1
    tur: dongu_yasagi
    gerekce: "Döngüler modülleri birbirine bağlar."
    duzeltme: "Ortak sorumluluğu ayrı bir modüle taşı."
""",
    "en": """version: 1
package_roots: ["src"]
layers:
  app: ["myproject", "myproject.*"]
rules:
  - id: no-cycles
    type: no_cycles
    reason: "Cycles tie modules together."
    fix: "Move the shared responsibility into its own module."
""",
}

_FORM_TEXT = {
    "tr": {
        "title": "Depo analizi", "workspace": "Yerel analiz", "heading": "Git deposunu analiz et",
        "intro": "Yerel depo yolunu ve mimari kurallarını gir. Rapor, ihlallerin Git geçmişinde nasıl değiştiğini gösterir.",
        "repo_label": "Git deposunun klasör yolu", "repo_placeholder": "C:\\Projeler\\ornek-proje",
        "limit_label": "En yeni kaç commit?", "rules_label": "YAML kuralları",
        "rules_hint": "Paket kökünü ve katman desenlerini hedef deponun Python modüllerine göre düzenle. "
                      "Başlangıç dosyası için: stratum init",
        "submit": "Depoyu analiz et", "demo": "Demoyu aç",
        "invalid": "Bir depo yolu ve 1 ile 500 arasında bir commit sayısı gir.",
    },
    "en": {
        "title": "Repository analysis", "workspace": "Local analysis", "heading": "Analyze a Git repository",
        "intro": "Enter a local repository path and its architecture rules. The report shows how violations "
                 "changed across the Git history.",
        "repo_label": "Repository folder", "repo_placeholder": "/path/to/project",
        "limit_label": "How many recent commits?", "rules_label": "YAML rules",
        "rules_hint": "Adjust the package root and layer patterns to the target repository's Python modules. "
                      "For a starter file run: stratum init",
        "submit": "Analyze repository", "demo": "Open the demo",
        "invalid": "Enter a repository path and a commit count between 1 and 500.",
    },
}

RunAnalysis = Callable[[Path, Path, int], ReportModel]


class LocalAnalysisServer(HTTPServer):
    def __init__(self, port: int, directory: Path, analyze: RunAnalysis, language: str = "tr") -> None:
        super().__init__(("127.0.0.1", port), _AnalysisHandler)
        self.language = language if language in _FORM_TEXT else "tr"
        self.origin = f"http://127.0.0.1:{self.server_port}"
        self.token = token_urlsafe(32)
        self.analyze = analyze
        demo_repo = directory / "examples" / "demo_repo"
        demo_rules = directory / "demo.yaml"
        self.demo = (str(demo_repo), demo_rules.read_text(encoding="utf-8")) if (
            (demo_repo / ".git").exists() and demo_rules.is_file()
        ) else None


class _AnalysisHandler(BaseHTTPRequestHandler):
    server: LocalAnalysisServer
    timeout = 10

    def do_GET(self) -> None:
        if not self._valid_host():
            self.send_error(403)
        elif self.path == "/":
            repo, rules = self.server.demo or ("", _STARTER[self.server.language])
            self._form(repo, rules, "40")
        elif self.path == "/style.css":
            css = files("stratum.interface.reporters").joinpath("html_report.css").read_text(encoding="utf-8")
            self._send(css, content_type="text/css")
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        if not self._valid_host() or self.headers.get("Origin", self.server.origin) != self.server.origin:
            self.send_error(403)
            return
        if self.path != "/analyze":
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/x-www-form-urlencoded":
            self.send_error(415)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 256 * 1024:
                raise ValueError
            values = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True, max_num_fields=8)
        except (UnicodeError, ValueError):
            self.send_error(400)
            return

        fields = {key: next(iter(items), "") for key, items in values.items()}
        if not compare_digest(fields.get("token", "").encode(), self.server.token.encode()):
            self.send_error(403)
            return

        repo, rules = fields.get("repo", "").strip(), fields.get("rules", "")
        limit = fields.get("limit", "40")
        if fields.get("demo") and self.server.demo:
            repo, rules = self.server.demo
            limit = "8"
        try:
            max_commits = int(limit) if limit.isascii() and limit.isdecimal() and len(limit) <= 3 else 0
            if not 1 <= max_commits <= 500 or not repo:
                raise AnalysisError(_FORM_TEXT[self.server.language]["invalid"])
            report = _render_analysis(
                Path(repo).expanduser().resolve(), rules, max_commits, self.server.analyze, self.server.language,
            )
        except (AnalysisError, OSError, ValueError) as error:
            self._form(repo, rules, limit, str(error))
            return
        self._send(report)

    def _valid_host(self) -> bool:
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def _form(self, repo: str, rules: str, limit: str, error: str = "") -> None:
        template = files("stratum.interface").joinpath("analysis_form.html").read_text(encoding="utf-8")
        text = _FORM_TEXT[self.server.language]
        html = Template(template).substitute(
            {key: escape(value) for key, value in text.items()},
            lang=self.server.language,
            repo=escape(repo), rules=escape(rules), limit=escape(limit), token=escape(self.server.token),
            error=f'<p class="form-error" role="alert">{escape(error)}</p>' if error else "",
            demo_button=(
                '<button type="submit" class="secondary" name="demo" value="1" formnovalidate>'
                f'{escape(text["demo"])}</button>'
                if self.server.demo else ""
            ),
        )
        self._send(html, status=400 if error else 200, form=True)

    def _send(self, text: str, *, status: int = 200, content_type: str = "text/html", form: bool = False) -> None:
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        if form:
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'self'; form-action 'self'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)


def _render_analysis(repo: Path, rules: str, limit: int, analyze: RunAnalysis, language: str = "tr") -> str:
    with TemporaryDirectory(prefix="stratum-rules-") as directory:
        path = Path(directory) / "rules.yaml"
        path.write_text(rules, encoding="utf-8")
        try:
            report = analyze(repo, path, limit)
        except AnalysisError as error:
            raise AnalysisError(str(error).removeprefix(f"{path}: ")) from error
    return HtmlReporter(repo.name, workspace=True, language=language).render(report)


def serve(port: int, analyze: RunAnalysis, language: str = "tr") -> None:
    if not 0 <= port <= 65535:
        raise AnalysisError("Port numarası 0 ile 65535 arasında olmalı.")
    with LocalAnalysisServer(port, Path.cwd(), analyze, language) as server:
        print(server.origin, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return
