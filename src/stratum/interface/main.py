
import argparse
import sys
from collections.abc import Sequence
from contextlib import closing
from datetime import UTC, datetime
from io import TextIOWrapper
from pathlib import Path

from stratum.application.analysis_service import AnalysisService
from stratum.application.errors import AnalysisError
from stratum.application.ports import Reporter
from stratum.application.report_model import ReportModel
from stratum.infrastructure.ast_import_extractor import AstImportExtractor
from stratum.infrastructure.disk_parse_cache import DiskParseCache
from stratum.infrastructure.git_commit_source import GitCommitSource
from stratum.infrastructure.yaml_rule_source import YamlRuleSource
from stratum.interface.local_web import serve
from stratum.interface.reporters.console_reporter import ConsoleReporter
from stratum.interface.reporters.html_reporter import HtmlReporter
from stratum.interface.reporters.json_reporter import JsonReporter


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper) and stream.encoding.lower() != "utf-8":
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    options = _parser().parse_args(argv)
    try:
        if options.command == "serve":
            serve(options.port, _analyze_local)
            return 0
        with closing(GitCommitSource(options.repo, getattr(options, "rev", "HEAD"))) as source:
            cache = None if options.no_cache else DiskParseCache(source.git_directory / "stratum-cache")
            service = _service(source, cache)
            if options.command == "check":
                report = service.analyze(options.rules, max_commits=1)
                _write_output(ConsoleReporter().render(report), None)
                # An incomplete layer mapping silently disables rules, so it must not pass as clean.
                problem = report.commits[-1].coverage.problem(allow_unmatched=options.allow_unmatched)
                if problem is not None:
                    raise AnalysisError(f"Katman kapsamı eksik: {problem}")
                return int(report.active_count > 0)

            report = service.analyze(
                options.rules,
                since=options.since,
                max_commits=options.max_commits,
                include_graph=options.format == "html",
            )
        reporter: Reporter[ReportModel]
        if options.format == "html":
            reporter = HtmlReporter(options.repo.resolve().name)
        else:
            reporter = JsonReporter() if options.format == "json" else ConsoleReporter()
        _write_output(reporter.render(report), options.output)
        return 0
    except (AnalysisError, OSError) as error:
        print(f"stratum: {error}", file=sys.stderr)
        return 2


def _service(source: GitCommitSource, cache: DiskParseCache | None = None) -> AnalysisService:
    return AnalysisService(source, AstImportExtractor(), YamlRuleSource(), cache)


def _analyze_local(repo: Path, rules: Path, limit: int) -> ReportModel:
    with closing(GitCommitSource(repo)) as source:
        return _service(source).analyze(rules, max_commits=limit, include_graph=True)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="stratum", description="Stratum - Mimari Erozyon Analiz Araci")
    commands = parser.add_subparsers(dest="command", required=True)
    analyze = commands.add_parser("analyze", help="Git geçmişinde mimari ihlalleri izle")
    _add_common_arguments(analyze)
    analyze.add_argument("--rev", default="HEAD", help="analizin biteceği Git revizyonu (varsayılan: HEAD)")
    analyze.add_argument(
        "--since", type=_parse_since, metavar="ISO-8601", help="başlangıç tarihi veya saati (ofset yoksa UTC)"
    )
    analyze.add_argument("--max-commits", type=_positive_int, help="en yeni N commit'i analiz et")
    analyze.add_argument("--format", choices=("console", "json", "html"), default="console", help="rapor biçimi")
    analyze.add_argument("--output", type=Path, help="raporu UTF-8 dosyasına yaz")

    check = commands.add_parser("check", help="HEAD commit'indeki aktif ihlalleri denetle")
    _add_common_arguments(check)
    check.add_argument(
        "--allow-unmatched",
        action="store_true",
        help="katmansız modüller varken de denetimi geçerli say (modül hiç yoksa yine hata verir)",
    )
    web = commands.add_parser("serve", help="yerel tarayıcıda depo ve kural seç")
    web.add_argument("--port", type=int, metavar="PORT", default=0)
    return parser


def _add_common_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--repo", required=True, type=Path, help="yerel Git deposu")
    parser.add_argument("--rules", required=True, type=Path, help="YAML kural dosyası")
    parser.add_argument("--no-cache", action="store_true", help="ham import önbelleğini devre dışı bırak")


def _parse_since(value: str) -> datetime:
    try:
        instant = datetime.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("ISO-8601 tarih veya saat girin, örneğin 2026-12-07") from error
    return instant if instant.tzinfo is not None else instant.replace(tzinfo=UTC)


def _positive_int(value: str) -> int:
    try:
        result = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("pozitif bir tam sayı girin") from error
    if result < 1:
        raise argparse.ArgumentTypeError("pozitif bir tam sayı girin")
    return result


def _write_output(text: str, path: Path | None) -> None:
    if path is not None:
        path.write_text(text, encoding="utf-8", newline="\n")
        return
    stream = getattr(sys.stdout, "buffer", None)
    if stream is None:
        sys.stdout.write(text)
    else:
        stream.write(text.encode("utf-8"))


if __name__ == "__main__":
    raise SystemExit(main())
